# tca9548a.py — 8-channel I2C multiplexer (TI TCA9548A, datasheet SCPS207). Address 0x70–0x77 through A2..A0.
# One control byte: bit n enables channel n ("Control Register" section); 0 disables all.


class TCA9548A:
    def __init__(self, i2c, addr=0x70):
        self.i2c, self.addr, self.current = i2c, addr, None

    def channel(self, n):
        if n != self.current:
            self.i2c.writeto(self.addr, bytes([0 if n is None else 1 << n]))
            self.current = n
