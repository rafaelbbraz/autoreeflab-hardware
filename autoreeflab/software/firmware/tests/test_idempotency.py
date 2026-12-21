"""Idempotent resend: the same id returns the same reply without repeating the action; memory of the last 16 ids."""
from conftest import reply_of


def _no_envelope(msgs):
    return [{k: v for k, v in m.items() if k not in ("seq", "crc")} for m in msgs]


def test_same_id_returns_the_same_reply_and_does_not_dose_again(assemble):
    n, hal, h = assemble()
    a = h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.2}, cid="c-0193a1c2-81")
    mass, hlen = hal.mass_g("t"), len(hal.history)
    b = h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.2}, cid="c-0193a1c2-81")
    assert _no_envelope(a) == _no_envelope(b)                    # same reply (dose_done + ack)
    assert [m["seq"] for m in b] != [m["seq"] for m in a]        # but with new seq and crc
    assert len(hal.history) == hlen and abs(hal.mass_g("t") - mass) < 0.002


def test_resend_after_reconnecting(assemble):
    n, hal, h = assemble()
    a = h.cmd("read", {"cell": "t", "channels": ["mass"]}, cid="c-test-rc")
    h.tr.connect()                                               # the link dropped and came back
    n.step()
    b = h.cmd("read", {"cell": "t", "channels": ["mass"]}, cid="c-test-rc")
    assert _no_envelope(a) == _no_envelope(b)


def test_memory_keeps_the_last_16(assemble):
    n, hal, h = assemble()
    ids = ["c-test-m%02d" % i for i in range(20)]
    for i in ids:
        h.cmd("stir", {"cell": "c", "rpm": 100}, cid=i)
    st = reply_of(h.cmd("state", {}))["res"]
    assert st["last_ids"] == ids[-16:]                           # oldest to newest
    # the 1st already left the memory: resending runs it again (the executor only resends pending ids, which are always there)
    mlen = len(n.memory)
    h.cmd("stir", {"cell": "c", "rpm": 100}, cid=ids[0])
    assert reply_of(h.cmd("state", {}))["res"]["last_ids"][-1] == ids[0] and len(n.memory) == mlen


def test_error_after_actuating_is_also_stored(assemble):
    n, hal, h = assemble(flow={"reagent": 0.0})                  # jammed mini: the dose stops at the maximum time
    a = reply_of(h.cmd("dose", {"cell": "t", "channel": 6, "mass_g": 0.02}, cid="c-test-jam"))
    assert a["code"] == "interlock"
    hlen = len(hal.history)
    b = reply_of(h.cmd("dose", {"cell": "t", "channel": 6, "mass_g": 0.02}, cid="c-test-jam"))
    assert _no_envelope([a]) == _no_envelope([b]) and len(hal.history) == hlen


def test_restart_loses_the_memory_and_changes_the_boot(assemble):
    n1, hal, h = assemble()
    h.cmd("stir", {"cell": "t", "rpm": 100}, cid="c-test-r1")
    from arl import startup
    from arl.transport import MemoryTransport
    tr = MemoryTransport()
    n2 = startup.assemble(n1.cfg, hal, tr)                       # same hardware, firmware restarted
    assert n2.boot != n1.boot and n2.memory == [] and not hal.any_on()   # boots switched off
