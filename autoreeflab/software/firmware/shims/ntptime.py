"""MicroPython `ntptime` shim for the PC. PC ONLY: the PC clock is already right; settime() only checks `fail`
(tests simulate NTP not answering)."""
fail = False
host = "pool.ntp.org"


def settime():
    if fail:
        raise OSError(110, "NTP timeout (fake)")
