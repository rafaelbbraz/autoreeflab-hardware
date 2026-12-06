# ads1220.py — ADC delta-sigma de 24 bits por SPI (TI ADS1220, datasheet SBAS501C). Usado na placa A do fluorímetro
# (C6) para ler os 2 OPT101, um de cada vez, em modo de disparo único (single-shot).
#  - SPI modo 1 (CPOL 0, CPHA 1), até 10 MHz (datasheet §8.5.1); aqui 1 MHz.
#  - comandos (§8.5.3): RESET 0x06, START/SYNC 0x08, RDATA 0x10, WREG 0x40 | (reg << 2) | (n - 1).
#  - registro 0: MUX[7:4] (1000 = AIN0–AVSS, 1001 = AIN1–AVSS), GAIN[3:1], PGA_BYPASS[0] = 1 (entrada simples
#    contra AVSS pede o PGA desligado, §8.3.2.1); registro 1: DR 000 = 20 SPS, modo normal, single-shot;
#    registro 2: VREF[7:6] = 11 → AVDD–AVSS como referência (a saída do OPT101 passa dos 2,048 V internos);
#    registro 3: DRDYM = 0 (fim de conversão só no pino DRDY).
#  - dado: 24 bits em complemento de 2, MSB primeiro; V = contas / 2^23 × VREF.
import utime

RESET, START, RDATA = 0x06, 0x08, 0x10
MUX_AVSS = {0: 0x8, 1: 0x9, 2: 0xA, 3: 0xB}     # AINx contra AVSS


def wreg(reg, n=1):
    return 0x40 | (reg << 2) | (n - 1)


def contas_de(b):
    v = (b[0] << 16) | (b[1] << 8) | b[2]
    return v - (1 << 24) if v & 0x800000 else v


class ADS1220:
    TEMPO_MAX_MS = 120          # 20 SPS: 50 ms + folga (tabela de tempos de conversão, §8.3.6)

    def __init__(self, spi, cs, drdy=None, vref_V=3.3):
        self.spi, self.cs, self.drdy, self.vref = spi, cs, drdy, vref_V
        self.cs.value(1)
        self._cmd(bytes([RESET]))
        utime.sleep_ms(1)        # 50 µs + 32 períodos do relógio depois do RESET
        self._cmd(bytes([wreg(1, 3), 0x00, 0xC0, 0x00]))

    def _cmd(self, buf, ler=0):
        self.cs.value(0)
        try:
            self.spi.write(buf)
            return self.spi.read(ler) if ler else None
        finally:
            self.cs.value(1)

    def ler_V(self, entrada):
        """um disparo na entrada AINx (contra AVSS), em volts"""
        self._cmd(bytes([wreg(0), (MUX_AVSS[entrada] << 4) | 0x01, START]))
        t0 = utime.ticks_ms()
        if self.drdy is None:
            utime.sleep_ms(self.TEMPO_MAX_MS)
        else:
            while self.drdy.value():
                if utime.ticks_diff(utime.ticks_ms(), t0) > self.TEMPO_MAX_MS:
                    raise OSError("ADS1220 sem DRDY")
                utime.sleep_ms(2)
        b = self._cmd(bytes([RDATA]), 3)
        return contas_de(b) / 8388608 * self.vref
