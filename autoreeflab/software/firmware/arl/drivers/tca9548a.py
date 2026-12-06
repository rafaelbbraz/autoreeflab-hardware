# tca9548a.py — multiplexador I2C de 8 canais (TI TCA9548A, datasheet SCPS207). Endereço 0x70–0x77 por A2..A0.
# Um byte de controle: o bit n liga o canal n (seção "Control Register"); 0 desliga todos.


class TCA9548A:
    def __init__(self, i2c, end=0x70):
        self.i2c, self.end, self.atual = i2c, end, None

    def canal(self, n):
        if n != self.atual:
            self.i2c.writeto(self.end, bytes([0 if n is None else 1 << n]))
            self.atual = n
