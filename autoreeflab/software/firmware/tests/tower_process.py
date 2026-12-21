"""Helpers of the process-level tests: pc.py (the whole standalone tower, fake HAL) in another process, real clock,
plus what the tests read from its "flash" folder (settings.json, config.json, run.json, journal/)."""
import json
import os
import queue
import subprocess
import sys
import threading
import time

PC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pc.py")
DEVICE_ID = "tower-223344556677"          # pc.py's default --unique-id 0011223344556677


class Tower:
    def __init__(self, data, core_url, *extra):
        self.p = subprocess.Popen([sys.executable, PC, "--data-dir", str(data), "--core-url", core_url,
                                   "--portal-port", "0", "--fast", *extra],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.lines = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for ln in self.p.stdout:
            self.lines.put(ln.split())

    def expect(self, word, timeout=15):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                ln = self.lines.get(timeout=0.2)
            except queue.Empty:
                if self.p.poll() is not None:
                    raise AssertionError(self.p.stderr.read())
                continue
            if ln[:len(word)] == word:
                return ln
        raise AssertionError("did not print %s" % word)

    def silent(self, word, seconds):
        """True when the tower does NOT print `word` for `seconds`"""
        try:
            self.expect(word, seconds)
        except AssertionError:
            assert self.p.poll() is None, self.p.stderr.read()
            return True
        return False

    def kill(self):
        """power cut: SIGKILL, nothing runs after it"""
        if self.p.poll() is None:
            self.p.kill()
            self.p.wait(5)


Device = Tower                            # any instrument: Device(data, core_url, "--instrument", "probes", ...)


def wait(pred, timeout=30):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        time.sleep(0.05)
    return False


def read(data, name):
    try:
        with open(os.path.join(str(data), name)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def journal_files(data):
    d = os.path.join(str(data), "journal")
    return sorted(f for f in os.listdir(d) if f.endswith(".jl")) if os.path.isdir(d) else []


def provision(data, core, config=None, token="tok-provisioned"):
    """a tower that was already claimed: Wi-Fi + token in settings.json (and an optional saved config.json)"""
    os.makedirs(str(data), exist_ok=True)
    core.tokens[token] = DEVICE_ID
    with open(os.path.join(str(data), "settings.json"), "w") as f:
        json.dump({"wifi_ssid": "home", "wifi_password": "pw", "core_url": core.url, "token": token, "poll_s": 1,
                   "device_id": DEVICE_ID}, f)
    if config is not None:
        with open(os.path.join(str(data), "config.json"), "w") as f:
            json.dump(config, f)


def state_chain(events, run):
    """the run's state events in seq order as (from, to); asserts every `from` is the previous `to`"""
    st = sorted((e for e in events if e["type"] == "state" and e.get("run") == run), key=lambda e: e["seq"])
    chain = [(e["body"]["from"], e["body"]["to"]) for e in st]
    for (_, prev_to), (frm, to) in zip(chain, chain[1:]):
        assert frm == prev_to, ("broken state chain", chain)
    assert chain and chain[0] == (None, "scheduled"), chain
    return chain


def assert_nothing_lost(events):
    """every seq from the first to the last arrived exactly once (the Core keeps events by id)"""
    seqs = sorted(e["seq"] for e in events)
    assert seqs == list(range(seqs[0], seqs[-1] + 1)), "missing or repeated seq"
