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
