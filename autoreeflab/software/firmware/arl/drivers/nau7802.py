# nau7802.py — 24-bit scale ADC (Nuvoton NAU7802, datasheet rev 1.7; fixed address 0x2A).
# Registers: PU_CTRL 0x00 (RR b0, PUD b1, PUA b2, PUR b3, CS b4, CR b5, AVDDS b7), CTRL1 0x01 (GAIN b2:0,
# VLDO b5:3), CTRL2 0x02 (CALS b2, CRS b6:4), ADCO 0x12–0x14 (signed 24 bits), ADC 0x15, PGA_PWR 0x1C.
# Copied from monitor-diy/firmware_pico/nau7802.py, non-blocking: `read()` returns the last finished conversion.
import utime

ADDR = 0x2A


class NAU7802:
    def __init__(self, i2c, select=None):
        self.i2c, self.sel = i2c, select or (lambda: None)
        self.last, self.t = None, None
        self.sel()
        self._w(0x00, 0x01)
        utime.sleep_ms(1)                              # reset
        self._w(0x00, 0x02)                            # PUD
        t = utime.ticks_ms()
        while not self._r(0x00) & 0x08:                # waits for PUR
            if utime.ticks_diff(utime.ticks_ms(), t) > 500:
                raise OSError("NAU7802 did not power up")
        self._w(0x01, (0b100 << 3) | 0b111)            # LDO 3.3 V, gain 128
        self._w(0x00, 0x02 | 0x04 | 0x80)              # PUD + PUA + internal LDO
        self._w(0x02, (0b001 << 4))                    # 20 samples/s
        self._w(0x15, 0x30)                            # ADC chopper off (manufacturer recommendation)
        self._w(0x1C, self._r(0x1C) | 0x80)            # PGA capacitor
        self._w(0x02, self._r(0x02) | 0x04)            # internal calibration
        utime.sleep_ms(600)
        self._w(0x00, self._r(0x00) | 0x10)            # CS: starts converting

    def _w(self, reg, v):
        self.i2c.writeto_mem(ADDR, reg, bytes([v]))

    def _r(self, reg):
        return self.i2c.readfrom_mem(ADDR, reg, 1)[0]

    def read(self, wait_ms=120):
        """raw count; waits for the next conversion up to wait_ms (20 SPS = 50 ms)"""
        self.sel()
        t = utime.ticks_ms()
        while not self._r(0x00) & 0x20:                # CR: conversion ready
            if utime.ticks_diff(utime.ticks_ms(), t) > wait_ms:
                if self.last is None:
                    raise OSError("NAU7802 without reading")
                return self.last
            utime.sleep_ms(2)
        b = self.i2c.readfrom_mem(ADDR, 0x12, 3)
        v = (b[0] << 16) | (b[1] << 8) | b[2]
        self.last = v - (1 << 24) if v & 0x800000 else v
        return self.last

    def mean(self, n=4):
        xs = sorted(self.read() for _ in range(n))
        xs = xs[n // 4: n - n // 4] or xs
        return sum(xs) / len(xs)
