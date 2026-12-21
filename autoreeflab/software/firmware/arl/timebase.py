# timebase.py — wall time for the events of a standalone instrument: NTP (MicroPython `ntptime`) with a "valid" flag,
# the Core's server_time as fallback, ISO 8601 in/out and UUID v7 (RFC 9562). Between syncs the time follows
# ticks_ms (re-anchored on every read, so the 2**30 wrap of the RP2040 ticks never bites). Without a valid time the
# tower starts no scheduled run (STANDALONE.md, journey 5).
import os
import utime
from arl import clock

RESYNC_MS = 24 * 3600 * 1000          # NTP again once a day
RETRY_MS = 60 * 1000                  # while invalid, try every minute


def _ntp():
    import ntptime
    ntptime.settime()                 # sets the RTC (UTC)
    return utime.time()


class TimeSync:
    def __init__(self, ntp=None):
        self.ntp = ntp or _ntp
        self.valid, self.source = False, None
        self._ms, self._t = 0, 0
        self.synced = self.tried = None

    def sync(self):
        self.tried = clock.now()
        try:
            s = self.ntp()
        except Exception:
            return False
        self.set_ms(int(s * 1000), "ntp")
        return True

    def set_ms(self, ms, source):
        self._ms, self._t = int(ms), clock.now()
        self.valid, self.source, self.synced = True, source, clock.now()

    def now_ms(self):
        if not self.valid:
            return None
        t = clock.now()
        self._ms += utime.ticks_diff(t, self._t)
        self._t = t
        return self._ms

    def due(self):
        if self.tried is None:
            return True
        if not self.valid or self.source != "ntp":
            return clock.since(self.tried) >= RETRY_MS
        return clock.since(self.synced) >= RESYNC_MS


# ====================================================================================================== ISO 8601
def _days(y, m, d):
    """days since 1970-01-01 (H. Hinnant, days_from_civil)"""
    y -= m <= 2
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    return era * 146097 + yoe * 365 + yoe // 4 - yoe // 100 + doy - 719468


def _civil(days):
    z = days + 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + 3 if mp < 10 else mp - 9
    return yoe + era * 400 + (m <= 2), m, d


def iso(ms):
    """Unix ms → 2026-12-20T14:03:22.418Z (the contract format)"""
    days, r = divmod(int(ms), 86400000)
    y, mo, d = _civil(days)
    s, frac = divmod(r, 1000)
    return "%04d-%02d-%02dT%02d:%02d:%02d.%03dZ" % (y, mo, d, s // 3600, s // 60 % 60, s % 60, frac)


def parse_iso(text):
    """2026-12-20T14:03:22.418Z / …+00:00 / …-03:00 / without fraction → Unix ms. ValueError if malformed."""
    t = text.strip()
    if len(t) < 19 or t[4] != "-" or t[7] != "-" or t[10] not in "T " or t[13] != ":" or t[16] != ":":
        raise ValueError("not ISO 8601: %s" % text)
    ms = (_days(int(t[0:4]), int(t[5:7]), int(t[8:10])) * 86400 + int(t[11:13]) * 3600 + int(t[14:16]) * 60
          + int(t[17:19])) * 1000
    rest = t[19:]
    if rest.startswith("."):
        i = 1
        while i < len(rest) and rest[i].isdigit():
            i += 1
        ms += int((rest[1:i] + "000")[:3])
        rest = rest[i:]
    if rest in ("", "Z", "z"):
        return ms
    if rest[0] in "+-" and len(rest) >= 6:
        off = (int(rest[1:3]) * 60 + int(rest[4:6])) * 60000
        return ms - off if rest[0] == "+" else ms + off
    raise ValueError("not ISO 8601: %s" % text)


# ====================================================================================================== UUID v7
_last = [0, 0]                        # ms and 12-bit counter of the last UUID made


def uuid7(ms):
    """UUID v7, lowercase: 48 bits of Unix ms, version 7, 12-bit counter (monotonic within the same ms, RFC 9562
    method 1), variant 10 and 62 random bits."""
    ms = int(ms)
    if ms <= _last[0]:
        ms, c = _last[0], _last[1] + 1
        if c > 0xFFF:
            ms, c = ms + 1, 0
    else:
        b = os.urandom(2)
        c = ((b[0] << 8) | b[1]) & 0x3FF          # start low to leave room in the same ms
    _last[0], _last[1] = ms, c
    r = os.urandom(9)
    h = "".join("%02x" % x for x in r)
    m = "%012x" % ms
    return "%s-%s-7%03x-%x%s-%s" % (m[:8], m[8:], c, 8 | (r[0] & 3), h[2:5], h[5:17])
