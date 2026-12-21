"""MicroPython `utime` shim to run the firmware on the PC (CPython). PC ONLY: it does not go to the Pico.

Two modes:
- real (default): ticks_ms() is the system monotonic clock; sleep_ms() really sleeps;
- fake (tests): use_fake() → time only moves in sleep_ms() or advance(ms). The interlocks become deterministic
  (a 15 s pump ceiling = 15000 ms of fake clock, without waiting).
Like on the Pico, ticks_ms() wraps around at 2**30 (TICKS_PERIOD): the firmware may only use ticks_diff/ticks_add."""
import time as _time

TICKS_PERIOD = 1 << 30
_fake = None           # None = real clock; int = fake clock ms
_hooks = []            # functions called on every fake clock advance (e.g. a test feeds a command at a given time)


def use_fake(start_ms=TICKS_PERIOD - 10_000):
    """turns on the fake clock; starts 10 s before the counter wraps, to catch errors from not using ticks_diff"""
    global _fake
    _fake = start_ms
    del _hooks[:]


def use_real():
    global _fake
    _fake = None
    del _hooks[:]


def on_advance(f):
    _hooks.append(f)


def advance(ms):
    global _fake
    if _fake is None:
        _time.sleep(ms / 1000)
        return
    if not _hooks:
        _fake += int(ms)
        return
    for _ in range(int(ms)):        # 1 ms at a time: the hooks see every instant
        _fake += 1
        for g in list(_hooks):
            g()


def ticks_ms():
    if _fake is not None:
        return _fake % TICKS_PERIOD
    return int(_time.monotonic() * 1000) % TICKS_PERIOD


def ticks_add(t, d):
    return (t + d) % TICKS_PERIOD


def ticks_diff(a, b):
    d = (a - b) % TICKS_PERIOD
    return d - TICKS_PERIOD if d >= TICKS_PERIOD // 2 else d


def sleep_ms(ms):
    if ms > 0:
        advance(ms)


def sleep(s):
    sleep_ms(int(s * 1000))


def time():
    return _time.time()
