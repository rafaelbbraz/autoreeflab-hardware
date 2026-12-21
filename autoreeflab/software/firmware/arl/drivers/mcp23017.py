# mcp23017.py — 16-output expander (Microchip MCP23017, datasheet DS20001952C).
# Address 0x20–0x27 through pins A2..A0 ("Control byte format" table). With IOCON.BANK = 0 (default after reset):
# IODIRA 0x00, IODIRB 0x01 (1 = input, 0 = output), GPIOA 0x12, GPIOB 0x13, OLATA 0x14, OLATB 0x15.
# Copied and trimmed from monitor-diy/firmware_pico/mcp23017.py. First writes the level, then turns into output: nothing switches on.
IODIRA, IODIRB, OLATA, OLATB = 0x00, 0x01, 0x14, 0x15


class MCP23017:
    def __init__(self, i2c, addr):
        self.i2c, self.addr = i2c, addr
        self.olat = {"A": 0x00, "B": 0x00}
        self._w(OLATA, 0)
        self._w(OLATB, 0)
        self._w(IODIRA, 0x00)
        self._w(IODIRB, 0x00)

    def _w(self, reg, val):
        self.i2c.writeto_mem(self.addr, reg, bytes([val]))

    def bits(self, port, levels):
        """several bits of the same port in a single write (the 2 INs of a mini change together)"""
        v = self.olat[port]
        for b in levels:
            v = (v | (1 << b)) if levels[b] else (v & ~(1 << b))
        self.olat[port] = v & 0xFF
        self._w(OLATA if port == "A" else OLATB, self.olat[port])

    def clear(self):
        self.olat = {"A": 0, "B": 0}
        self._w(OLATA, 0)
        self._w(OLATB, 0)
