"""Each firmware interlock, with the fake clock (deterministic). They hold inside the firmware itself."""
import machine
import utime
import pytest

from arl.safety import Interlock
from conftest import reply_of


# ------------------------------------------------------------------ hardware watchdog
def test_watchdog_on_and_fed_during_a_long_action(assemble):
    n, hal, h = assemble()
    assert hal.wdt.timeout == 8000
    h.cmd("rinse", {"cell": "t", "cycles": 2})
    assert hal.wdt.feeds > 100 and hal.wdt.longest_gap <= 2 * n.cfg.PERIOD_MS


def test_watchdog_resets_if_the_loop_hangs(assemble):
    n, hal, h = assemble()
    n.step()
    utime.advance(n.cfg.WDT_MS + 1)          # the loop hung (stuck I2C, infinite loop…): nobody feeds
    assert hal.wdt.expired()                 # on the Pico the RP2040 resets; the outputs boot at 0 (pull-down, doc 04)


# ------------------------------------------------------------------ maximum time per pump
def test_jammed_pump_stops_at_the_maximum_time(assemble):
    n, hal, h = assemble(flow={"reagent": 0.0})
    t0 = utime.ticks_ms()
    e = reply_of(h.cmd("dose", {"cell": "t", "channel": 6, "mass_g": 0.02}))
    dt = utime.ticks_diff(utime.ticks_ms(), t0)
    ceiling = (3.0 * 0.02 / 0.012 + 10) * 1000               # TIME_FACTOR × predicted + margin = 15 s
    assert e["code"] == "interlock" and "pump_time" in e["msg"]
    assert ceiling <= dt <= ceiling + 100 and not hal.any_on()


def test_ceiling_per_type_holds_even_without_a_dose(assemble):
    n, hal, h = assemble(MAX_TIME_S={"sample": 1, "ro": 1, "waste": 1, "hcl": 1, "tris": 1, "reagent": 1})
    n.safety.pump_on(14)
    utime.advance(1001)
    with pytest.raises(Interlock) as e:
        n.safety.check()
    assert e.value.reason == "pump_time" and not hal.pumps


# ------------------------------------------------------------------ dose limited by the scale
def test_runaway_dose_is_cut_by_the_scale(assemble):
    n, hal, h = assemble(flow={"reagent": 2.0})             # 40× the flow: would overshoot the target between two readings
    e = reply_of(h.cmd("dose", {"cell": "t", "channel": 6, "mass_g": 0.02}))
    assert e["type"] == "err" and e["code"] in ("interlock", "limit")
    assert hal.mass_g("t") <= 0.02 + 0.005 + 2.0 * n.cfg.PERIOD_MS / 1000 + 0.002   # at most 1 step past the ceiling
    assert not hal.pumps


def test_full_cell_refuses_the_dose(assemble):
    n, hal, h = assemble(MAX_MASS_G=10.0)
    e = reply_of(h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 12.0}))
    assert e["code"] == "limit" and hal.history == []


# ------------------------------------------------------------------ leak
def test_leak_in_the_middle_of_a_dose(assemble):
    n, hal, h = assemble()
    k = len(h.tr.outputs)
    h.at_ms(500, lambda: setattr(hal, "leaking", True))
    h.feed_cmd("dose", {"cell": "t", "channel": 1, "mass_g": 8.2})
    n.step()
    msgs = h.outputs(k)
    evs = [m.get("event") for m in msgs if m["type"] == "evt"]
    assert evs[:2] == ["leak", "safe_state"]
    assert msgs[-1]["type"] == "err" and msgs[-1]["code"] == "interlock" and "leak" in msgs[-1]["msg"]
    assert not hal.any_on() and hal.mass_g("t") < 4
    # with the loop open, nothing switches on
    assert reply_of(h.cmd("stir", {"cell": "t", "rpm": 300}))["code"] == "interlock"
    assert reply_of(h.cmd("state", {}))["res"]["safe"] is True
    # the loop closed: warns and accepts again (the executor decides what to do)
    hal.leaking = False
    k = len(h.tr.outputs)
    n.step()
    assert h.outputs(k)[0]["data"] == {"loop": "closed"}
    assert reply_of(h.cmd("stir", {"cell": "t", "rpm": 300}))["type"] == "ack"


def test_leak_while_idle_switches_the_stirrer_off(assemble):
    n, hal, h = assemble()
    h.cmd("stir", {"cell": "t", "rpm": 300})
    assert hal.any_on()
    hal.leaking = True
    n.step()
    assert not hal.any_on()


# ------------------------------------------------------------------ never connected
def test_never_connected_stays_quiet(assemble):
    n, hal, h = assemble(connect=False)
    for _ in range(400):
        n.step()
        utime.sleep_ms(20)
    assert h.tr.outputs == []                               # nothing on, nothing to warn about


# ------------------------------------------------------------------ one pump per cell
def test_never_two_pumps_in_the_same_cell(assemble):
    n, hal, h = assemble()
    n.safety.pump_on(1)
    with pytest.raises(Interlock) as e:
        n.safety.pump_on(3)
    assert e.value.reason == "cell_busy"
    n.safety.pump_on(13)                                    # another cell may
    assert set(hal.pumps) == {1, 13}
    n.safety.all_off()


def test_whole_session_never_runs_two_in_the_same_cell(assemble):
    n, hal, h = assemble()
    for action, args in [("rinse", {"cell": "t", "cycles": 2, "acid": True}), ("purge", {"cell": "t", "times": 2}),
                         ("dose", {"cell": "t", "channel": 1, "mass_g": 8.2}), ("drain", {"cell": "t"}),
                         ("rinse", {"cell": "c", "cycles": 1}), ("dose", {"cell": "c", "channel": 16, "mass_g": 0.15})]:
        assert reply_of(h.cmd(action, args))["type"] == "ack", action
    assert hal.max_per_cell == {"t": 1, "c": 1}


# ------------------------------------------------------------------ dock and sensor
def test_out_of_dock_does_not_dose_nor_weigh(assemble):
    n, hal, h = assemble()
    hal.out_of_dock = True
    assert reply_of(h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 1.0}))["code"] == "interlock"
    assert reply_of(h.cmd("read", {"cell": "t", "channels": ["mass"]}))["code"] == "interlock"
    assert hal.history == []


def test_failing_sensor_becomes_err_sensor_and_switches_off(assemble):
    n, hal, h = assemble()
    h.cmd("stir", {"cell": "t", "rpm": 300})
    hal.sensor_failure = "scale"
    e = reply_of(h.cmd("dose", {"cell": "t", "channel": 1, "mass_g": 1.0}))
    assert e["code"] == "sensor" and not hal.any_on()
