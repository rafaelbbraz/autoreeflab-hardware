# journal.py — the event journal of a standalone instrument, in flash (STANDALONE.md, step 8).
# Append-only segment files <root>/<first seq, 10 digits>.jl, one contract 2.1 event (envelope) per line. The `seq`
# keeps growing across restarts (the newest segment tells where it stopped; <root>/seq remembers it when every segment
# was uploaded). upload() sends the oldest whole segments (≤ batch ≤ 500 events) to POST /api/device/events as ONE
# streamed batch {"edge": device_id, "events": [...]} — the body never sits in RAM — and deletes each segment whose
# ids all came back in the Core's `ids`. Storage is bounded: past max_bytes the oldest segment is dropped and an
# `alert` event `journal_full` says how many events were lost.
# Events recorded before the clock is valid are written with "t": null and a "!" line prefix (plus the boot id); at
# upload, events of the same boot get t = now − (uptime now − t_mono_ms); events of an older boot get the upload time.
import json
import os
from arl import clock
from arl.timebase import iso, uuid7
from arl.settings import read_json, write_json, remove

MAX_BATCH = 500
BOOT = "".join("%02x" % b for b in os.urandom(4))


def _join(root, name):
    return root + "/" + name


class Journal:
    def __init__(self, root, edge, timesync, segment_events=100, max_bytes=256 * 1024, uptime=None):
        self.root, self.edge, self.ts = root, edge, timesync
        self.segment_events = min(segment_events, MAX_BATCH)
        self.max_bytes = max_bytes
        self.uptime = uptime or clock.Uptime()
        try:
            os.mkdir(root)
        except OSError:
            pass
        self.segs = []                    # [first_seq, n_events, bytes], oldest first
        for name in sorted(f for f in os.listdir(root) if f.endswith(".jl")):
            n, size = self._check(_join(root, name))
            if n:
                self.segs.append([int(name[:-3]), n, size])
        if self.segs:
            self.seq = self.segs[-1][0] + self.segs[-1][1]
        else:
            self.seq = read_json(_join(root, "seq"), 1)
        self.sealed = False               # True: the next event opens a new segment
        self._dropping = False

    # ------------------------------------------------------------------ files
    def _path(self, first):
        return _join(self.root, "%010d.jl" % first)

    def _check(self, path):
        """→ (events, bytes); drops a torn last line (power cut in the middle of an append)"""
        n, size, torn = 0, 0, False
        with open(path, "rb") as f:
            while True:
                ln = f.readline()
                if not ln:
                    break
                if not ln.endswith(b"\n"):
                    torn = True
                    break
                n += 1
                size += len(ln)
        if torn:
            tmp = path + ".tmp"
            with open(path, "rb") as f, open(tmp, "wb") as g:
                for _ in range(n):
                    g.write(f.readline())
            remove(path)
            os.rename(tmp, path)
        if n == 0:
            remove(path)
        return n, size

    @property
    def bytes(self):
        return sum(s[2] for s in self.segs)

    def pending(self):
        return sum(s[1] for s in self.segs)

    # ------------------------------------------------------------------ record
    def record(self, type, body, run=None, device="tower", cell=None):
        """appends one event; returns the envelope (t None while the clock is not valid)"""
        now = self.ts.now_ms()
        mono = self.uptime()
        ev = {"id": uuid7(now if now is not None else mono), "edge": self.edge, "run": run, "seq": self.seq,
              "type": type, "t": iso(now) if now is not None else None, "t_mono_ms": mono, "body": body}
        if device:
            ev["device"] = device
        if cell:
            ev["cell"] = cell
        if now is None:
            tagged = dict(ev)
            tagged["_boot"] = BOOT
            line = "!" + json.dumps(tagged) + "\n"
        else:
            line = json.dumps(ev) + "\n"
        data = line.encode()
        if self.sealed or not self.segs or self.segs[-1][1] >= self.segment_events:
            self.segs.append([self.seq, 0, 0])
            self.sealed = False
        seg = self.segs[-1]
        with open(self._path(seg[0]), "ab") as f:
            f.write(data)
        seg[1] += 1
        seg[2] += len(data)
        self.seq += 1
        self._bound()
        return ev

    def _bound(self):
        if self._dropping:
            return
        dropped, first, last = 0, None, None
        while self.bytes > self.max_bytes and len(self.segs) > 1:
            s = self.segs.pop(0)
            remove(self._path(s[0]))
            dropped += s[1]
            first = s[0] if first is None else first
            last = s[0] + s[1] - 1
        if dropped:
            self._dropping = True
            try:
                self.record("alert", {"event": "journal_full", "dropped": dropped, "first_seq": first, "last_seq": last})
            finally:
                self._dropping = False

    # ------------------------------------------------------------------ upload
    def _lines(self, chosen, now):
        """the events of the chosen segments, as bytes, with the time fixed"""
        mono = self.uptime()
        for s in chosen:
            with open(self._path(s[0]), "rb") as f:
                while True:
                    ln = f.readline()
                    if not ln:
                        break
                    ln = ln.rstrip(b"\n")
                    if ln[:1] == b"!":
                        ev = json.loads(ln[1:])
                        t = now - (mono - ev["t_mono_ms"]) if ev.pop("_boot", None) == BOOT else now
                        ev["t"] = iso(t)
                        ln = json.dumps(ev).encode()
                    yield ln

    def upload(self, post, batch=100):
        """post(body_fn, length) → response with .status and .json(). Returns the HTTP status (200 = sent), or None
        when there is nothing to send or no valid time yet. Raises OSError when offline (nothing is lost)."""
        now = self.ts.now_ms()
        if not self.segs or now is None:
            return None
        batch = min(batch, MAX_BATCH)
        self.sealed = True                # the current segment closes: it can be deleted after the upload
        chosen, n = [], 0
        for s in self.segs:
            if chosen and n + s[1] > batch:
                break
            chosen.append(s)
            n += s[1]
        head = ('{"edge": "%s", "events": [' % self.edge).encode()
        tail = b"]}"
        length = len(head) + len(tail) + n - 1
        for ln in self._lines(chosen, now):
            length += len(ln)

        def body():
            yield head
            first = True
            for ln in self._lines(chosen, now):
                yield ln if first else b"," + ln
                first = False
            yield tail
        r = post(body, length)
        if r.status == 200:
            ids = set(r.json().get("ids") or [])
            for s in chosen:
                if all(ev_id in ids for ev_id in self._ids(s)):
                    self._delete(s)
        elif r.status in (400, 422):      # outside the contract / not JSON: would block the queue forever
            for s in chosen:
                self._delete(s)
            try:
                errors = (r.json() or {}).get("errors", [])[:3]
            except ValueError:
                errors = []
            self.record("error", {"reason": "batch rejected by the Core", "errors": errors,
                                  "first_seq": chosen[0][0], "last_seq": chosen[-1][0] + chosen[-1][1] - 1})
        return r.status

    def events(self):
        """every stored event, oldest first (tests and debugging; t stays None while unknown)"""
        for s in list(self.segs):
            with open(self._path(s[0]), "rb") as f:
                while True:
                    ln = f.readline()
                    if not ln:
                        break
                    ev = json.loads(ln.lstrip(b"!"))
                    ev.pop("_boot", None)
                    yield ev

    def _ids(self, s):
        with open(self._path(s[0]), "rb") as f:
            while True:
                ln = f.readline()
                if not ln:
                    break
                yield json.loads(ln.lstrip(b"!"))["id"]

    def clear(self):
        """forgets every stored event (factory reset / device removed: the next owner starts clean); seq goes on"""
        for s in list(self.segs):
            self._delete(s)
        self.sealed = False

    def _delete(self, s):
        remove(self._path(s[0]))
        self.segs.remove(s)
        if not self.segs:
            write_json(_join(self.root, "seq"), self.seq)
