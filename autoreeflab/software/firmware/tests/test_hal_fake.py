# The fake HAL used on the PC: a stalled host must not make the simulated pumps overshoot a dose.
import utime
from arl import startup
from arl.hal_fake import HalFake, MAX_STEP_S, FAST_FLOW


def test_a_stalled_host_does_not_jump_the_pump_past_the_dose(monkeypatch):
    hal = HalFake(startup.config("tower"))
    hal.start()
    clock = [utime.ticks_ms()]
    monkeypatch.setattr(utime, "ticks_ms", lambda: clock[0])
    hal._t = clock[0]
    before = hal.mass_g("t")
    hal.pump(1, 1)                       # sample pump of cell t
    clock[0] += 500                      # the host froze for 0.5 s
    after = hal.mass_g("t")
    assert after - before <= FAST_FLOW["sample"] * MAX_STEP_S + 0.002      # + scale noise
    assert after > before


def test_a_normal_loop_iteration_is_integrated_in_full(monkeypatch):
    """the firmware waits PERIOD_MS (20 ms) per loop turn, but the host's sleep(0.02) returns after ~26-30 ms (macOS
    timer slack; more under load or timer coalescing). That time must reach the simulated pumps: dropping it made the
    pumps run at 50-70 % of their flow and every real-clock test (pc.py) slower in proportion to the host's timer slack"""
    hal = HalFake(startup.config("tower"))
    hal.start()
    clock = [utime.ticks_ms()]
    monkeypatch.setattr(utime, "ticks_ms", lambda: clock[0])
    hal._t = clock[0]
    hal.pump(6, 1)                       # KH TIT (reagent flow)
    before = hal.pumped.get(6, 0.0)
    for _ in range(10):
        clock[0] += 30                   # 10 loop turns of 30 ms
        hal.mass_g("t")
    assert abs((hal.pumped[6] - before) - FAST_FLOW["reagent"] * 0.3) < 1e-9
