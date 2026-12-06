# nau7802.py — ADC de 24 bits da balança (Nuvoton NAU7802, datasheet rev 1.7; endereço fixo 0x2A).
# Registradores: PU_CTRL 0x00 (RR b0, PUD b1, PUA b2, PUR b3, CS b4, CR b5, AVDDS b7), CTRL1 0x01 (GAIN b2:0,
# VLDO b5:3), CTRL2 0x02 (CALS b2, CRS b6:4), ADCO 0x12–0x14 (24 bits com sinal), ADC 0x15, PGA_PWR 0x1C.
# Copiado de monitor-diy/firmware_pico/nau7802.py, sem bloquear: `ler()` devolve a última conversão pronta.
import utime

END = 0x2A


class NAU7802:
    def __init__(self, i2c, selecionar=None):
        self.i2c, self.sel = i2c, selecionar or (lambda: None)
        self.ultima, self.t = None, None
        self.sel()
        self._w(0x00, 0x01)
        utime.sleep_ms(1)                              # reset
        self._w(0x00, 0x02)                            # PUD
        t = utime.ticks_ms()
        while not self._r(0x00) & 0x08:                # espera PUR
            if utime.ticks_diff(utime.ticks_ms(), t) > 500:
                raise OSError("NAU7802 não ligou")
        self._w(0x01, (0b100 << 3) | 0b111)            # LDO 3,3 V, ganho 128
        self._w(0x00, 0x02 | 0x04 | 0x80)              # PUD + PUA + LDO interno
        self._w(0x02, (0b001 << 4))                    # 20 amostras/s
        self._w(0x15, 0x30)                            # chopper do ADC desligado (recomendação do fabricante)
        self._w(0x1C, self._r(0x1C) | 0x80)            # capacitor do PGA
        self._w(0x02, self._r(0x02) | 0x04)            # calibração interna
        utime.sleep_ms(600)
        self._w(0x00, self._r(0x00) | 0x10)            # CS: começa a converter

    def _w(self, reg, v):
        self.i2c.writeto_mem(END, reg, bytes([v]))

    def _r(self, reg):
        return self.i2c.readfrom_mem(END, reg, 1)[0]

    def ler(self, espera_ms=120):
        """contagem bruta; espera a próxima conversão até espera_ms (20 SPS = 50 ms)"""
        self.sel()
        t = utime.ticks_ms()
        while not self._r(0x00) & 0x20:                # CR: conversão pronta
            if utime.ticks_diff(utime.ticks_ms(), t) > espera_ms:
                if self.ultima is None:
                    raise OSError("NAU7802 sem leitura")
                return self.ultima
            utime.sleep_ms(2)
        b = self.i2c.readfrom_mem(END, 0x12, 3)
        v = (b[0] << 16) | (b[1] << 8) | b[2]
        self.ultima = v - (1 << 24) if v & 0x800000 else v
        return self.ultima

    def media(self, n=4):
        xs = sorted(self.ler() for _ in range(n))
        xs = xs[n // 4: n - n // 4] or xs
        return sum(xs) / len(xs)
