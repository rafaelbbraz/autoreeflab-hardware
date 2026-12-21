"""Step 8: NTP time with a "valid" flag, UUID v7, and the event journal in flash (segments, seq that survives a
restart, upload in batches to the Core, bounded storage)."""
import json
import os
import re
from datetime import datetime, timezone

import ntptime
import pytest
import utime

import validate
from arl import timebase as T
from arl.journal import Journal
from arl.settings import read_json

UUID7 = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
DEV = "tower-223344556677"


# ------------------------------------------------------------------------------------------------------ time
def test_iso_and_back():
    ms = int(datetime(2026, 12, 20, 14, 3, 22, 418000, tzinfo=timezone.utc).timestamp() * 1000)
    assert T.iso(ms) == "2026-12-20T14:03:22.418Z"
    assert T.parse_iso("2026-12-20T14:03:22.418Z") == ms
    assert T.parse_iso("2026-12-20T14:03:22Z") == ms - 418
    assert T.parse_iso("2026-12-20T11:03:22.418-03:00") == ms
    assert T.iso(0) == "1970-01-01T00:00:00.000Z" and T.iso(951782400000) == "2000-02-29T00:00:00.000Z"


def test_time_is_invalid_until_ntp_answers():
    ts = T.TimeSync()
    assert not ts.valid and ts.now_ms() is None
    ntptime.fail = True
    try:
        assert ts.sync() is False and not ts.valid
    finally:
        ntptime.fail = False
    assert ts.sync() is True and ts.valid
    a = ts.now_ms()
    assert abs(a - utime.time() * 1000) < 2000
    utime.advance(1500)
    assert ts.now_ms() - a == 1500                       # follows ticks_ms (no jumps between syncs)


def test_server_time_is_the_fallback():
    ts = T.TimeSync()
    ts.set_ms(T.parse_iso("2026-12-20T10:00:00Z"), "core")
    assert ts.valid and ts.source == "core" and T.iso(ts.now_ms()) == "2026-12-20T10:00:00.000Z"


def test_resync_is_due_once_a_day_and_every_minute_while_invalid():
    ts = T.TimeSync()
    assert ts.due()
    ntptime.fail = True
    ts.sync()
    ntptime.fail = False
    assert not ts.due()
    utime.advance(61000)
    assert ts.due()
    ts.sync()
    utime.advance(3600_000)
    assert not ts.due()
    utime.advance(23 * 3600_000)
    assert ts.due()


def test_uuid7_format_order_and_uniqueness():
    T._last[:] = [0, 0]                                   # forget the UUIDs other tests made
    ms = 1766232000000
    ids = [T.uuid7(ms) for _ in range(300)] + [T.uuid7(ms + 1)]
    assert all(UUID7.match(i) for i in ids)
    assert ids == sorted(ids) and len(set(ids)) == len(ids)
    assert int(ids[0].replace("-", "")[:12], 16) == ms


# ------------------------------------------------------------------------------------------------------ journal
@pytest.fixture
def clock_ok():
    ts = T.TimeSync()
    ts.set_ms(T.parse_iso("2026-12-20T10:00:00Z"), "core")
    return ts


def make(tmp_path, ts, **kw):
    return Journal(str(tmp_path / "journal"), DEV, ts, **kw)


class Post:
    """plays POST /api/device/events: validates the streamed batch with the contract and returns the ids"""

    def __init__(self, status=200, keep=None):
        self.status, self.batches, self.keep = status, [], keep

    def __call__(self, body_fn, length):
        data = b"".join(body_fn())
        assert len(data) == length
        batch = json.loads(data)
        assert not validate.errors("event", batch), validate.errors("event", batch)[:3]
        self.batches.append(batch)
        ids = [e["id"] for e in batch["events"]]
        if self.keep is not None:
            ids = ids[:self.keep]

        class R:
            status = self.status

            def json(s):
                return {"ids": ids, "new": len(ids), "duplicates": 0} if self.status == 200 else {"error": "x"}
        return R()


def test_events_are_contract_events_with_growing_seq(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok)
    a = j.record("state", {"from": None, "to": "scheduled", "protocol": "kh", "version": 1, "step": None}, run=T.uuid7(1))
    b = j.record("dose", {"command": "c-1", "step": "s", "channel": 1, "source": "sample", "requested_mass_g": 2,
                          "mass_g": 2.001}, cell="t")
    assert (a["seq"], b["seq"]) == (1, 2) and a["device"] == "tower" and b["cell"] == "t"
    assert not validate.errors("event", {"edge": DEV, "events": [a, b]})
    assert j.pending() == 2


def test_seq_and_events_survive_a_restart(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok, segment_events=3)
    for i in range(7):
        j.record("alert", {"event": "x", "i": i})
    j2 = make(tmp_path, clock_ok, segment_events=3)
    assert j2.pending() == 7 and j2.record("alert", {"event": "y"})["seq"] == 8
    assert len([f for f in os.listdir(tmp_path / "journal") if f.endswith(".jl")]) == 3


def test_a_torn_last_line_is_dropped_on_restart(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok)
    j.record("alert", {"event": "a"})
    j.record("alert", {"event": "b"})
    seg = [f for f in os.listdir(tmp_path / "journal") if f.endswith(".jl")][0]
    with open(tmp_path / "journal" / seg, "a") as f:
        f.write('{"id": "half')                          # power cut in the middle of an append
    j2 = make(tmp_path, clock_ok)
    assert j2.pending() == 2 and j2.record("alert", {"event": "c"})["seq"] == 3
    post = Post()
    j2.upload(post)
    assert [e["seq"] for e in post.batches[0]["events"]] == [1, 2, 3]


def test_upload_in_batches_and_delete_what_the_core_confirmed(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok, segment_events=50)
    for i in range(230):
        j.record("alert", {"event": "x", "i": i})
    post = Post()
    while j.pending():
        assert j.upload(post, batch=100) == 200
    assert [len(b["events"]) for b in post.batches] == [100, 100, 30]
    assert [e["seq"] for b in post.batches for e in b["events"]] == list(range(1, 231))
    assert not [f for f in os.listdir(tmp_path / "journal") if f.endswith(".jl")]
    assert make(tmp_path, clock_ok).record("alert", {"event": "after"})["seq"] == 231     # seq never goes back


def test_batch_never_exceeds_500(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok, segment_events=100)
    for i in range(650):
        j.record("alert", {"event": "x"})
    post = Post()
    j.upload(post, batch=10000)
    assert len(post.batches[0]["events"]) == 500


def test_segments_the_core_did_not_confirm_stay(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok, segment_events=10)
    for i in range(20):
        j.record("alert", {"event": "x"})
    assert j.upload(Post(keep=15), batch=20) == 200      # 2nd segment only half confirmed
    assert j.pending() == 10
    assert j.upload(Post(status=401)) == 401 and j.pending() == 10
    assert j.upload(Post(status=503)) == 503 and j.pending() == 10


def test_offline_upload_keeps_everything(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok)
    j.record("alert", {"event": "x"})

    def down(body_fn, length):
        raise OSError("no route")
    with pytest.raises(OSError):
        j.upload(down)
    assert j.pending() == 1


def test_events_before_the_clock_is_valid_get_their_time_from_the_uptime(tmp_path):
    ts = T.TimeSync()
    j = make(tmp_path, ts)
    e = j.record("alert", {"event": "restart"})
    assert e["t"] is None
    utime.advance(5000)
    post = Post()
    assert j.upload(post) is None and not post.batches       # no valid time yet: nothing goes out
    ts.set_ms(T.parse_iso("2026-12-20T10:00:05Z"), "ntp")
    assert j.upload(post) == 200
    assert post.batches[0]["events"][0]["t"] == "2026-12-20T10:00:00.000Z"


def test_full_storage_drops_the_oldest_segment_with_an_alert(tmp_path, clock_ok):
    j = make(tmp_path, clock_ok, segment_events=20, max_bytes=20000)
    for i in range(300):
        j.record("reading", {"command": "c-1", "step": "x", "data": {"ph_mV": 1.0 * i}, "t_ms": i, "raw": True})
    assert j.bytes <= 20000 + 2000
    post = Post()
    while j.pending():
        j.upload(post, batch=500)
    evs = [e for b in post.batches for e in b["events"]]
    full = [e for e in evs if e["type"] == "alert" and e["body"]["event"] == "journal_full"]
    assert full and full[0]["body"]["dropped"] > 0 and evs[-1]["seq"] > 300
    assert evs[0]["seq"] > 1                                  # the oldest went away
