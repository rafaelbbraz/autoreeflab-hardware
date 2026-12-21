# ads1220.py — 24-bit delta-sigma ADC over SPI (TI ADS1220, datasheet SBAS501C). Used on board A of the fluorometer
# (C6) to read the 2 OPT101, one at a time, in single-shot mode.
#  - SPI mode 1 (CPOL 0, CPHA 1), up to 10 MHz (datasheet §8.5.1); here 1 MHz.
#  - commands (§8.5.3): RESET 0x06, START/SYNC 0x08, RDATA 0x10, WREG 0x40 | (reg << 2) | (n - 1).
#  - register 0: MUX[7:4] (1000 = AIN0–AVSS, 1001 = AIN1–AVSS), GAIN[3:1], PGA_BYPASS[0] = 1 (single-ended input
#    against AVSS needs the PGA off, §8.3.2.1); register 1: DR 000 = 20 SPS, normal mode, single-shot;
#    register 2: VREF[7:6] = 11 → AVDD–AVSS as reference (the OPT101 output goes above the internal 2.048 V);
#    register 3: DRDYM = 0 (end of conversion only on the DRDY pin).
#  - data: 24 bits two's complement, MSB first; V = counts / 2^23 × VREF.
import utime

RESET, START, RDATA = 0x06, 0x08, 0x10
MUX_AVSS = {0: 0x8, 1: 0x9, 2: 0xA, 3: 0xB}     # AINx against AVSS


def wreg(reg, n=1):
    return 0x40 | (reg << 2) | (n - 1)


def counts_of(b):
    v = (b[0] << 16) | (b[1] << 8) | b[2]
    return v - (1 << 24) if v & 0x800000 else v


class ADS1220:
    MAX_TIME_MS = 120           # 20 SPS: 50 ms + margin (conversion time table, §8.3.6)

    def __init__(self, spi, cs, drdy=None, vref_V=3.3):
        self.spi, self.cs, self.drdy, self.vref = spi, cs, drdy, vref_V
        self.cs.value(1)
        self._cmd(bytes([RESET]))
        utime.sleep_ms(1)        # 50 µs + 32 clock periods after RESET
        self._cmd(bytes([wreg(1, 3), 0x00, 0xC0, 0x00]))

    def _cmd(self, buf, nread=0):
        self.cs.value(0)
        try:
            self.spi.write(buf)
            return self.spi.read(nread) if nread else None
        finally:
            self.cs.value(1)

    def read_V(self, input_n):
        """one shot on input AINx (against AVSS), in volts"""
        self._cmd(bytes([wreg(0), (MUX_AVSS[input_n] << 4) | 0x01, START]))
        t0 = utime.ticks_ms()
        if self.drdy is None:
            utime.sleep_ms(self.MAX_TIME_MS)
        else:
            while self.drdy.value():
                if utime.ticks_diff(utime.ticks_ms(), t0) > self.MAX_TIME_MS:
                    raise OSError("ADS1220 without DRDY")
                utime.sleep_ms(2)
        b = self._cmd(bytes([RDATA]), 3)
        return counts_of(b) / 8388608 * self.vref
