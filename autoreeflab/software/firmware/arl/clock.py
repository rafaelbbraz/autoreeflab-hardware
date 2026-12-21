# clock.py — firmware clock. MicroPython's ticks_ms() wraps around (TICKS_PERIOD = 2**30 on the RP2040): only
# ticks_diff/ticks_add are used. `Uptime` accumulates the differences to get a t_ms that never goes back (contract t_ms).
import utime


def now():
    return utime.ticks_ms()


def since(t0):
    return utime.ticks_diff(utime.ticks_ms(), t0)


def sleep(ms):
    if ms > 0:
        utime.sleep_ms(int(ms))


class Uptime:
    def __init__(self):
        self._last = utime.ticks_ms()
        self.ms = 0

    def __call__(self):
        t = utime.ticks_ms()
        d = utime.ticks_diff(t, self._last)
        if d > 0:
            self.ms += d
        self._last = t
        return self.ms
