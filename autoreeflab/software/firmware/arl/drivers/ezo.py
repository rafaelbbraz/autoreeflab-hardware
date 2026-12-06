# ezo.py — circuitos EZO da Atlas Scientific em modo I2C (datasheets EZO-pH, EZO-EC e EZO-ORP, seção "I2C mode").
# Endereços padrão: pH 0x63 (99), EC 0x64 (100), ORP 0x62 (98). Protocolo: escreve o comando em ASCII, espera o tempo
# de processamento ("R": pH 900 ms, EC 600 ms, ORP 900 ms) e lê. O 1º byte é o código: 1 = ok, 2 = erro de sintaxe,
# 254 = ainda processando, 255 = sem dado; depois vem o texto ASCII terminado em 0.
import utime

ESPERA_R_MS = {0x63: 900, 0x64: 600, 0x62: 900, 0x66: 600}   # EZO-RTD: "R" leva 600 ms (datasheet EZO-RTD)


class EZO:
    def __init__(self, i2c, end):
        self.i2c, self.end = i2c, end

    def comando(self, txt, espera_ms):
        self.i2c.writeto(self.end, txt.encode())
        utime.sleep_ms(espera_ms)
        for _ in range(5):
            b = self.i2c.readfrom(self.end, 32)
            if b[0] == 1:
                return bytes(b[1:]).split(b"\x00")[0].decode()
            if b[0] != 254:
                raise OSError("EZO 0x%02x respondeu código %d a %s" % (self.end, b[0], txt))
            utime.sleep_ms(100)
        raise OSError("EZO 0x%02x não terminou %s" % (self.end, txt))

    def ler(self):
        """1º número da resposta de "R" (pH; EC em µS/cm; ORP em mV; RTD em °C)"""
        return float(self.comando("R", ESPERA_R_MS.get(self.end, 900)).split(",")[0])
