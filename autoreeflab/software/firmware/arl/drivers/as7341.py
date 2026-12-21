# as7341.py — 11-channel spectral sensor (ams AS7341, datasheet DS000504; fixed address 0x39).
# Registers (DS000504, "Register description"): ENABLE 0x80 (PON b0, SP_EN b1, SMUXEN b4), ATIME 0x81,
# ASTEP 0xCA/0xCB, CFG0 0xA9 (REG_BANK b4), CFG1 0xAA (AGAIN b4:0), STATUS2 0xA3 (AVALID b6), CFG6 0xAF (SMUX_CMD
# b4:3, 2 = write the configuration from RAM), CH0_DATA_L 0x95 … CH5_DATA_H 0xA0 (12 bytes), CONFIG 0x70 (LED_SEL b3),
# LED 0x74 (LED_ACT b7, LED_DRIVE b6:0 → 4 + 2·n mA). 0x70 and 0x74 need REG_BANK = 1.
# The 6 ADCs read 6 channels at a time: 2 SMUX configurations (bytes 0x00–0x13). The bytes come from the
# Adafruit_AS7341 library (setup_F1F4_Clear_NIR / setup_F5F8_Clear_NIR), which follows the ams SMUX application note:
# ESTIMATED until checked against the application note.
import utime

ADDR = 0x39
SMUX_F1F4 = bytes([0x30, 0x01, 0x00, 0x00, 0x00, 0x42, 0x00, 0x00, 0x50, 0x00,
                   0x00, 0x00, 0x20, 0x04, 0x00, 0x30, 0x01, 0x50, 0x00, 0x06])
SMUX_F5F8 = bytes([0x00, 0x00, 0x00, 0x40, 0x02, 0x00, 0x10, 0x03, 0x50, 0x10,
                   0x03, 0x00, 0x00, 0x00, 0x24, 0x00, 0x00, 0x50, 0x00, 0x06])


class AS7341:
    def __init__(self, i2c, select=None, atime=100, astep=999, gain=9):
        """t_int = (ATIME + 1) · (ASTEP + 1) · 2.78 µs ≈ 281 ms; gain 9 = 256×"""
        self.i2c, self.sel = i2c, select or (lambda: None)
        self.sel()
        self._w(0x80, 0x01)                     # PON
        self._w(0x81, atime)
        self._w(0xCA, astep & 0xFF)
        self._w(0xCB, astep >> 8)
        self._w(0xAA, gain)

    def _w(self, reg, v):
        self.i2c.writeto_mem(ADDR, reg, bytes([v]))

    def _r(self, reg, n=1):
        return self.i2c.readfrom_mem(ADDR, reg, n)

    def _smux(self, cfg):
        self._w(0x80, 0x01)                     # SP_EN off
        self._w(0xAF, 0x10)                     # SMUX_CMD = 2: write from RAM
        for i in range(20):
            self._w(i, cfg[i])
        self._w(0x80, 0x11)                     # PON + SMUXEN
        t = utime.ticks_ms()
        while self._r(0x80)[0] & 0x10:
            if utime.ticks_diff(utime.ticks_ms(), t) > 500:
                raise OSError("AS7341: SMUX did not finish")
            utime.sleep_ms(2)

    def _measure(self):
        self._w(0x80, 0x03)                     # PON + SP_EN
        t = utime.ticks_ms()
        while not self._r(0xA3)[0] & 0x40:      # AVALID
            if utime.ticks_diff(utime.ticks_ms(), t) > 2000:
                raise OSError("AS7341 without reading")
            utime.sleep_ms(10)
        b = self._r(0x95, 12)
        self._w(0x80, 0x01)
        return [b[2 * i] | (b[2 * i + 1] << 8) for i in range(6)]

    def led(self, on, ma=12):
        self.sel()
        self._w(0xA9, 0x10)                     # REG_BANK = 1 (access to 0x60–0x74)
        self._w(0x70, 0x08)                     # LED_SEL: the LDR pin drives the LED
        self._w(0x74, (0x80 | ((ma - 4) // 2)) if on else 0x00)
        self._w(0xA9, 0x00)

    def read(self):
        self.sel()
        self._smux(SMUX_F1F4)
        a = self._measure()
        self._smux(SMUX_F5F8)
        b = self._measure()
        return {"f1": a[0], "f2": a[1], "f3": a[2], "f4": a[3], "f5": b[0], "f6": b[1], "f7": b[2], "f8": b[3],
                "clear": a[4], "nir": a[5]}
