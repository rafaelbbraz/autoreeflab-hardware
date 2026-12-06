# mcp23017.py — expansor de 16 saídas (Microchip MCP23017, datasheet DS20001952C).
# Endereço 0x20–0x27 pelos pinos A2..A0 (tabela "Control byte format"). Com IOCON.BANK = 0 (padrão depois do reset):
# IODIRA 0x00, IODIRB 0x01 (1 = entrada, 0 = saída), GPIOA 0x12, GPIOB 0x13, OLATA 0x14, OLATB 0x15.
# Copiado e reduzido de monitor-diy/firmware_pico/mcp23017.py. Primeiro escreve o nível, depois vira saída: nada liga.
IODIRA, IODIRB, OLATA, OLATB = 0x00, 0x01, 0x14, 0x15


class MCP23017:
    def __init__(self, i2c, end):
        self.i2c, self.end = i2c, end
        self.ola = {"A": 0x00, "B": 0x00}
        self._w(OLATA, 0)
        self._w(OLATB, 0)
        self._w(IODIRA, 0x00)
        self._w(IODIRB, 0x00)

    def _w(self, reg, val):
        self.i2c.writeto_mem(self.end, reg, bytes([val]))

    def bits(self, porta, niveis):
        """vários bits da mesma porta numa escrita só (os 2 IN de uma mini mudam juntos)"""
        v = self.ola[porta]
        for b in niveis:
            v = (v | (1 << b)) if niveis[b] else (v & ~(1 << b))
        self.ola[porta] = v & 0xFF
        self._w(OLATA if porta == "A" else OLATB, self.ola[porta])

    def zerar(self):
        self.ola = {"A": 0, "B": 0}
        self._w(OLATA, 0)
        self._w(OLATB, 0)
