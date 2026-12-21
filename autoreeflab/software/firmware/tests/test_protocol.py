"""Contract 2.1 protocol in the firmware: hello/cap/evt on connect, cmd/ack/tel/evt/err, state, busy, stop."""
import json

import validate
from conftest import reply_of, check


def test_on_connect_sends_hello_cap_and_restart(assemble):
    n, hal, h = assemble("tower")
    hello, cap, restart = h.outputs()
    assert [hello["type"], cap["type"], restart["type"]] == ["hello", "cap", "evt"]
    assert hello["contract"] == "2.1" and hello["firmware"] == "0.5.0" and hello["seq"] == 1
    assert hello["model"] == "dual-tower-D6"
    assert cap["cells"] == ["t", "c"] and cap["channels"] == list(range(1, 31))
    assert {"dose", "state", "stop", "read"} <= set(cap["actions"]) and cap["limits"]["pumps_per_cell"] == 1
    assert cap["limits"]["max_mass_g"] == 40.0 and cap["limits"]["drawers"] == 20
    assert restart["event"] == "restart" and restart["data"] == {"boot": n.boot, "cause": "power_on"}
    # reconnecting: seq restarts, no other `restart`
    k = len(h.tr.outputs)
    h.tr.connect()
    n.step()
    new = h.outputs(k)
    assert [m["type"] for m in new] == ["hello", "cap"] and new[0]["seq"] == 1


def test_cap_of_each_instrument_passes_the_contract(assemble):
    for inst in ("tower", "probes", "fluorometer"):
        _, _, h = assemble(inst)
        assert all(m["dev"] == inst for m in h.outputs())


def test_state_returns_the_contract_format(assemble):
    n, _, h = assemble()
    h.cmd("stir", {"cell": "t", "rpm": 300}, cid="c-test-stir")
    r = reply_of(h.cmd("state", {}))
    assert r["type"] == "ack" and r["action"] == "state"
    assert set(r["res"]) == {"boot", "firmware", "contract", "last_ids", "busy", "safe"}
    assert r["res"]["last_ids"] == ["c-test-stir"] and r["res"]["boot"] == n.boot and r["res"]["contract"] == "2.1"
    assert validate.errors("message", r) == []
    # state is not stored in the memory
    assert reply_of(h.cmd("state", {}))["res"]["last_ids"] == ["c-test-stir"]


def test_new_boot_on_every_restart(assemble):
    boots = {assemble()[0].boot for _ in range(20)}
    assert len(boots) == 20


def test_wrong_crc_is_err_without_id_and_nothing_happens(assemble):
    n, hal, h = assemble()
    line = h.line("cmd", id="c-test-crc1", action="dose", args={"cell": "t", "channel": 6, "mass_g": 0.02})
    k = len(h.tr.outputs)
    h.tr.feed(line[:-3] + ("0" if line[-3] != "0" else "1") + line[-2:])   # changes the last hex digit of the crc
    n.step()
    (e,) = h.outputs(k)
    assert e["type"] == "err" and e["code"] == "crc" and "id" not in e
    assert hal.history == [] and n.memory == []


def test_lines_outside_the_contract(assemble):
    n, hal, h = assemble()
    cases = [("{not json", "format"), ('[1,2]', "format"),
             (h.line("evt", v="2.1", t_ms=1, event="restart"), "format"),
             (h.line("heartbeat", t_ms=1), "format"),                  # no link watch message: a standalone device
             (h.line("ack", id="c-test-0001", ok=True), "format")]
    for line, code in cases:
        k = len(h.tr.outputs)
        h.tr.feed(line)
        n.step()
        (e,) = h.outputs(k)
        assert e["type"] == "err" and e["code"] == code, line
    # another dev
    other = validate.sign({"v": validate.VERSION, "dev": "probes", "seq": 1, "type": "cmd", "id": "c-test-other", "action": "state"})
    k = len(h.tr.outputs)
    h.tr.feed(json.dumps(other))
    n.step()
    assert h.outputs(k)[0]["code"] == "format"
    assert hal.history == []


def test_contract_1_x_is_rejected(assemble):
    n, hal, h = assemble()
    for v in ("1.0", "1.1"):
        k = len(h.tr.outputs)
        h.tr.feed(h.line("cmd", v=v, id="c-test-old-" + v.replace(".", ""), action="read",
                         args={"cell": "t", "channels": ["mass"]}))
        n.step()
        (e,) = h.outputs(k)
        assert e["type"] == "err" and e["code"] == "format" and "id" not in e and v in e["msg"]
    assert n.memory == [] and hal.history == []


def test_unknown_action_and_bad_args(assemble):
    _, hal, h = assemble()
    assert reply_of(h.cmd("valve", {"n": 1, "open": True}))["code"] == "unknown_action"
    assert reply_of(h.cmd("dose", {"cell": "t", "channel": 16, "mass_g": 0.1}))["code"] == "format"   # channel of c
    assert reply_of(h.cmd("dose", {"cell": "t", "channel": 6}))["code"] == "format"                    # no mass
    assert reply_of(h.cmd("read", {"cell": "c", "channels": ["ph"]}))["code"] == "format"              # pH only on t
    assert reply_of(h.cmd("read", {"channels": ["mass"]}))["code"] == "format"                         # no cell
    assert reply_of(h.cmd("stir", {"cell": "t", "rpm": 5000}))["code"] == "limit"
    assert hal.history == []


def test_dose_sends_dose_done_and_ack_with_the_scale_mass(assemble):
    _, hal, h = assemble()
    msgs = h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.2}, cid="c-test-sample")
    evt, ack = msgs
    assert evt["event"] == "dose_done" and evt["cell"] == "t" and evt["data"]["channel"] == 1
    assert ack["ok"] and ack["cell"] == "t" and ack["action"] == "dose"
    assert abs(ack["res"]["mass_g"] - 8.2) <= max(0.005, 0.05 * 8.2)
    assert abs(hal.mass_g("t") - ack["res"]["mass_g"]) < 0.01
    assert not hal.pumps
    # small titrant: 0.02 g ± 5 mg
    ack = reply_of(h.cmd("dose", {"cell": "t", "channel": 6, "mass_g": 0.02}))
    assert ack["ok"] and abs(ack["res"]["mass_g"] - 0.02) <= 0.005


def test_read_from_tower_probes_and_fluorometer(assemble):
    _, hal, h = assemble()
    h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.0})
    tel, ack = h.cmd("read", {"cell": "t", "channels": ["ph", "temperature", "mass"]})
    assert set(tel["data"]) == {"ph_mV", "temperature_C", "mass_g"} and tel["cell"] == "t"
    assert -90 < tel["data"]["ph_mV"] < -70          # seawater pH 8.1: E0 400 − 59.16 × 8.1 ≈ −79 mV
    tel, _ = h.cmd("read", {"cell": "c", "channels": ["as7341"]})
    assert tel["data"]["as7341_f8"] == 18342 and len(tel["data"]) == 10
    tel, _ = h.cmd("read", {"channels": ["ec"]})
    assert tel["data"] == {"ec_mS": 53.0}
    _, _, p = assemble("probes")
    tel, ack = p.cmd("read", {"channels": ["ph", "orp", "temperature"]})
    assert set(tel["data"]) == {"ph_mV", "orp_mV", "temperature_C"} and "cell" not in tel
    assert reply_of(p.cmd("dose", {"channel": 1, "volume_uL": 10}))["code"] == "unknown_action"
    _, hf, f = assemble("fluorometer")
    evt, ack = f.cmd("dose", {"channel": 4, "volume_uL": 150})
    assert ack["res"] == {"volume_uL": 150, "channel": 4} and evt["data"]["volume_uL"] == 150
    tel, _ = f.cmd("read", {"channels": ["opa", "chl"]})
    d = tel["data"]
    assert set(d) == {"opa_V", "opa_dark_V", "opa_signal_V", "chl_V", "chl_dark_V", "chl_signal_V"}
    # channel 4 (ammonium standard) alone, no OPA yet: the UV sees the stray light; blue sees the ruby sphere + the water
    assert abs(d["opa_signal_V"] - 0.004) < 1e-4 and abs(d["chl_signal_V"] - 0.31) < 2e-3
    assert abs(d["opa_V"] - d["opa_dark_V"] - d["opa_signal_V"]) < 2e-6 and abs(d["opa_dark_V"] - 0.005) < 1e-9
    assert hf.leds == {"uv": False, "blue": False}       # both off at the end
    assert reply_of(f.cmd("dose", {"channel": 6, "volume_uL": 10}))["code"] == "format"


def test_rotate_waits_for_the_dock(assemble):
    _, hal, h = assemble()
    evt, ack = h.cmd("rotate", {"drawer": 19})
    assert evt["event"] == "rotate_done" and evt["data"]["drawer"] == 19 and ack["res"] == {"drawer": 19}
    assert ack["t_ms"] >= hal.ROTATION_MS


def test_tower_without_rotation_motor_refuses_rotate(assemble):
    n, hal, h = assemble()
    hal.has_rotation = False
    assert reply_of(h.cmd("rotate", {"drawer": 3}))["code"] == "unknown_action"
    assert "rotate" not in n.capabilities()["actions"]


def test_busy_state_and_stop_during_an_action(assemble):
    n, hal, h = assemble()
    k = len(h.tr.outputs)
    h.at_ms(3000, lambda: h.feed_cmd("dose", {"cell": "t", "channel": 6, "mass_g": 0.02}, cid="c-test-other"))
    h.at_ms(3500, lambda: h.feed_cmd("state", {}, cid="c-test-state"))
    h.at_ms(4000, lambda: h.feed_cmd("rinse", {"cell": "t", "cycles": 2}, cid="c-test-rinse"))   # the same id
    h.at_ms(6000, lambda: h.feed_cmd("stop", {}, cid="c-test-stop"))
    h.feed_cmd("rinse", {"cell": "t", "cycles": 2}, cid="c-test-rinse")
    n.step()
    msgs = h.outputs(k)
    by_id = {}
    for m in msgs:
        by_id.setdefault(m.get("id"), []).append(m)
    assert by_id["c-test-other"][0]["code"] == "busy"
    st = by_id["c-test-state"][0]
    assert st["res"]["busy"] is True and "c-test-rinse" not in st["res"]["last_ids"]
    assert by_id["c-test-stop"][0]["type"] == "ack" and by_id["c-test-stop"][0]["res"]["stopped"] == "c-test-rinse"
    rinse = by_id["c-test-rinse"]
    assert rinse[0]["code"] == "busy"                          # the same id resent during the action
    assert rinse[-1]["type"] == "err" and rinse[-1]["code"] == "interlock" and "stop" in rinse[-1]["msg"]
    assert not hal.any_on()
    # the stopped action stays in the memory: resending returns the same err, without rinsing again
    hlen = len(hal.history)
    assert reply_of(h.cmd("rinse", {"cell": "t", "cycles": 2}, cid="c-test-rinse"))["code"] == "interlock"
    assert len(hal.history) == hlen


def test_every_message_of_a_session_passes_the_contract(assemble):
    _, _, h = assemble()
    for action, args in [("rinse", {"cell": "t", "cycles": 1, "acid": True}), ("purge", {"cell": "t", "times": 1}),
                         ("dose", {"cell": "t", "channel": 1, "mass_g": 8.2}), ("stir", {"cell": "t", "rpm": 400}),
                         ("dose", {"cell": "t", "channel": 6, "mass_g": 0.02}), ("read", {"cell": "t", "channels": ["ph"]}),
                         ("drain", {"cell": "t", "leave_mL": 6}), ("rinse", {"cell": "c", "cycles": 1}),
                         ("stop", {}), ("state", {})]:
        r = reply_of(h.cmd(action, args))
        assert r["type"] == "ack", (action, r)
    for line in h.tr.outputs:
        check(line)


def test_dose_honours_the_protocol_tolerance(assemble):
    """the protocol's tolerance_g goes in the dose command: 8.2 ± 0.05 g must land inside ± 0.05 g, not the 5 % default"""
    _, hal, h = assemble()
    for _ in range(3):
        ack = reply_of(h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.2, "tolerance_g": 0.05}))
        assert ack.get("ok") and abs(ack["res"]["mass_g"] - 8.2) <= 0.05, ack.get("msg")
        hal.cells["t"]["kg"] = 0.0          # empty the cell for the next dose


def test_dose_tolerance_below_the_scale_resolution_is_refused(assemble):
    _, _, h = assemble()
    err = h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.2, "tolerance_g": 0.0001})[-1]
    assert err["type"] == "err" and err["code"] == "limit"      # out of range, like any other argument


def test_fine_pulse_adapts_to_the_measured_flow(assemble):
    """the pulse lasts what moves at most a quarter of the tolerance at the flow seen in the continuous phase"""
    import utime
    core, hal, h = assemble()
    safety = core.actions.safety
    pulses = []
    real_on = safety.pump_on
    t = {}
    def on(k, d, ceiling_ms=None):
        t["on"] = utime.ticks_ms()
        return real_on(k, d, ceiling_ms)
    real_off = safety.pump_off
    def off(k):
        if "on" in t:
            pulses.append(utime.ticks_diff(utime.ticks_ms(), t.pop("on")))
        return real_off(k)
    safety.pump_on, safety.pump_off = on, off
    ack = reply_of(h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.2, "tolerance_g": 0.05}))
    assert ack.get("ok"), ack.get("msg")
    flow = hal.flow["sample"]                                  # g/s of the fake sample pump
    fine = pulses[1:]                                          # [0] is the continuous phase
    assert fine and max(fine) <= 0.05 / 4 / flow * 1000 + 25, (fine, flow)   # + loop granularity
