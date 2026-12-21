# ezo.py — Atlas Scientific EZO circuits in I2C mode (EZO-pH, EZO-EC and EZO-ORP datasheets, "I2C mode" section).
# Default addresses: pH 0x63 (99), EC 0x64 (100), ORP 0x62 (98). Protocol: write the ASCII command, wait the processing
# time ("R": pH 900 ms, EC 600 ms, ORP 900 ms) and read. The 1st byte is the code: 1 = ok, 2 = syntax error,
# 254 = still processing, 255 = no data; then comes the ASCII text terminated by 0.
import utime

WAIT_R_MS = {0x63: 900, 0x64: 600, 0x62: 900, 0x66: 600}   # EZO-RTD: "R" takes 600 ms (EZO-RTD datasheet)


class EZO:
    def __init__(self, i2c, addr):
        self.i2c, self.addr = i2c, addr

    def command(self, txt, wait_ms):
        self.i2c.writeto(self.addr, txt.encode())
        utime.sleep_ms(wait_ms)
        for _ in range(5):
            b = self.i2c.readfrom(self.addr, 32)
            if b[0] == 1:
                return bytes(b[1:]).split(b"\x00")[0].decode()
            if b[0] != 254:
                raise OSError("EZO 0x%02x answered code %d to %s" % (self.addr, b[0], txt))
            utime.sleep_ms(100)
        raise OSError("EZO 0x%02x did not finish %s" % (self.addr, txt))

    def read(self):
        """1st number of the "R" answer (pH; EC in µS/cm; ORP in mV; RTD in °C)"""
        return float(self.command("R", WAIT_R_MS.get(self.addr, 900)).split(",")[0])
