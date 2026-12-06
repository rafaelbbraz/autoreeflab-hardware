# tempo.py — relógio do firmware. ticks_ms() do MicroPython dá a volta (TICKS_PERIOD = 2**30 no RP2040): só se usa
# ticks_diff/ticks_add. `Uptime` acumula as diferenças para ter um t_ms que nunca volta (campo t_ms do contrato).
import utime


def agora():
    return utime.ticks_ms()


def desde(t0):
    return utime.ticks_diff(utime.ticks_ms(), t0)


def dormir(ms):
    if ms > 0:
        utime.sleep_ms(int(ms))


class Uptime:
    def __init__(self):
        self._ult = utime.ticks_ms()
        self.ms = 0

    def __call__(self):
        t = utime.ticks_ms()
        d = utime.ticks_diff(t, self._ult)
        if d > 0:
            self.ms += d
        self._ult = t
        return self.ms
