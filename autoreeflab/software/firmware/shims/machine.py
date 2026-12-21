"""MicroPython `machine` shim for the PC. PC ONLY. The real firmware uses the Pico HAL (hal_pico.py); on the PC the
fake HAL does the work and does not touch these classes. They exist so hal_pico.py can be IMPORTED in the tests
(checks syntax and names) without a board."""
import utime

PWRON_RESET, WDT_RESET, SOFT_RESET, HARD_RESET = 1, 3, 5, 6
_cause = PWRON_RESET


def reset_cause():
    return _cause


def reset():
    raise SystemExit("machine.reset() on the PC")


def unique_id():
    return b"\x00\x11\x22\x33\x44\x55\x66\x77"


class Pin:
    IN, OUT, PULL_UP, PULL_DOWN = 0, 1, 1, 2

    def __init__(self, n, mode=0, pull=None, value=None):
        self.n, self.mode, self.pull = n, mode, pull
        self._v = value if value is not None else (1 if pull == Pin.PULL_UP else 0)

    def value(self, v=None):
        if v is None:
            return self._v
        self._v = 1 if v else 0

    def on(self):
        self._v = 1

    def off(self):
        self._v = 0


class SPI:
    """fake SPI: keeps what was written; read() returns `response` (for the ADS1220 test)."""
    def __init__(self, id=0, baudrate=1000000, polarity=0, phase=0, sck=None, mosi=None, miso=None):
        self.id, self.baudrate, self.polarity, self.phase = id, baudrate, polarity, phase
        self.writes = []
        self.response = b"\x00\x00\x00"

    def write(self, buf):
        self.writes.append(bytes(buf))

    def read(self, n, *_):
        return self.response[:n]


class PWM:
    def __init__(self, pin, freq=1000, duty_u16=0):
        self.pin, self._f, self._d = pin, freq, duty_u16

    def freq(self, f=None):
        if f is None:
            return self._f
        self._f = f

    def duty_u16(self, d=None):
        if d is None:
            return self._d
        self._d = d


class I2C:
    def __init__(self, n, scl=None, sda=None, freq=100_000):
        self.n = n

    def scan(self):
        return []

    def writeto(self, addr, buf):
        raise OSError(19, "no I2C on the PC")

    def readfrom(self, addr, n):
        raise OSError(19, "no I2C on the PC")

    def writeto_mem(self, addr, reg, buf):
        raise OSError(19, "no I2C on the PC")

    def readfrom_mem(self, addr, reg, n):
        raise OSError(19, "no I2C on the PC")


class UART:
    """fake UART: keeps what was written; read() returns `response` (the DRS answers nothing on the PC)"""
    def __init__(self, id=0, baudrate=9600, tx=None, rx=None, timeout=0):
        self.id, self.baudrate, self.tx, self.rx = id, baudrate, tx, rx
        self.writes = []
        self.response = b""

    def write(self, buf):
        self.writes.append(bytes(buf))
        return len(buf)

    def read(self, n=None):
        return self.response or None


class WDT:
    """fake watchdog: keeps the last feed. expired() tells whether the Pico would have reset."""
    last = None

    def __init__(self, id=0, timeout=8000):
        if timeout > 8388:
            raise ValueError("RP2040: maximum timeout 8388 ms")
        self.timeout = timeout
        self.feeds = 0
        self._t = utime.ticks_ms()
        self.longest_gap = 0
        WDT.last = self

    def feed(self):
        now = utime.ticks_ms()
        self.longest_gap = max(self.longest_gap, utime.ticks_diff(now, self._t))
        self._t = now
        self.feeds += 1

    def expired(self):
        return utime.ticks_diff(utime.ticks_ms(), self._t) > self.timeout
