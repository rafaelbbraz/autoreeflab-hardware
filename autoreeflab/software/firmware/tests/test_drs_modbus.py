# test_drs_modbus.py — T217: o Modbus da DRS conferido contra os quadros de exemplo do manual da Mean Well
# (DRS-240/480, p. 37–41 do manual: cad/c8_central/datasheets/DRS-240-480-manual.pdf).
import pytest
from arl import drs_modbus as M


@pytest.mark.parametrize("q, crc", [
    ("83 03 00 80 00 06", "DA 02"),          # ler 0x0080–0x0085 (MFR_ID) — p. 37
    ("83 04 00 60 00 01", "2F F6"),          # ler READ_VOUT — p. 37
    ("83 06 00 00 00 01", "56 28"),          # escrever OPERATION = ligado — p. 38
    ("83 06 00 20 15 E0", "99 3A"),          # VOUT_SET = 56 V — p. 40
    ("83 03 00 20 00 01", "9B E2"),          # ler VOUT_SET — p. 41
])
def test_crc_dos_quadros_do_manual(q, crc):
    b = bytes.fromhex(q)
    c = M.crc16(b)
    assert bytes([c & 0xFF, c >> 8]) == bytes.fromhex(crc)
    if q.startswith("83 04") or q.startswith("83 03 00 20"):
        reg = int(q[6:11].replace(" ", ""), 16)
        assert M.quadro(0x83, b[1], reg, 1) == b + bytes.fromhex(crc)


def test_resposta_do_manual_55V():
    r = bytes.fromhex("83 04 02 15 7C CE 5F")      # p. 38: 0x157C = 5 500 → 55,00 V
    assert M.resposta(r, 0x83, 4) == [0x157C]


def test_exemplo_do_manual_que_nao_fecha():
    # p. 41: a resposta da leitura de VOUT_SET aparece como 83 03 01 15E0 0574 ("1 byte" seguido de 2 bytes de dado);
    # o CRC 0x0574 não fecha nem com contagem 1 nem com 2: erro do manual. A resposta de 55 V (p. 38) fecha.
    for cont in (1, 2):
        c = M.crc16(bytes([0x83, 0x03, cont, 0x15, 0xE0]))
        assert bytes([c & 0xFF, c >> 8]) != bytes.fromhex("05 74")


def test_resposta_ruim_e_recusada():
    with pytest.raises(ValueError):
        M.resposta(bytes.fromhex("83 04 02 15 7C CE 5E"), 0x83, 4)    # CRC errado
    with pytest.raises(ValueError):
        M.resposta(bytes.fromhex("83 04 02 15 7C CE 5F"), 0x82, 4)    # outro endereço
    exc = bytes([0x83, 0x84, 0x02]); c = M.crc16(exc)
    with pytest.raises(ValueError, match="exceção"):
        M.resposta(exc + bytes([c & 0xFF, c >> 8]), 0x83, 4)


class UartFalsa:
    """responde como a DRS: lê o quadro, devolve o registrador pedido"""
    def __init__(self, regs): self.regs, self.saida, self.escritos = regs, b"", []
    def write(self, q):
        self.escritos.append(q); reg = (q[2] << 8) | q[3]
        if reg in self.regs:
            v = self.regs[reg] & 0xFFFF; r = bytes([0x83, 4, 2, v >> 8, v & 0xFF]); c = M.crc16(r)
            self.saida = r + bytes([c & 0xFF, c >> 8])
        else:
            self.saida = b""
    def read(self, n): s, self.saida = self.saida, b""; return s


class Pino:
    def __init__(self): self.hist = []
    def value(self, v): self.hist.append(v)


def test_leitura_completa_com_sinal_e_falhas():
    u = UartFalsa({M.READ_VBAT: 2656, M.READ_IBAT: -312, M.READ_BAT_TEMPERATURE: 254, M.READ_VOUT: 2730, M.READ_IOUT: 287,
                   M.FAULT_STATUS: 1 << 5})
    p = Pino(); d = M.DRS(u, p).ler()
    assert d == {"vbat_V": 26.56, "ibat_A": -3.12, "tbat_C": 25.4, "vout_V": 27.3, "iout_A": 2.87, "falhas": ["falta_de_rede"]}
    assert p.hist[:2] == [1, 0]                            # transmite e volta a ouvir
    assert all(q[1] == 4 and len(q) == 8 for q in u.escritos)


def test_registrador_que_nao_responde_some_da_leitura():
    d = M.DRS(UartFalsa({M.READ_VBAT: 2600})).ler()
    assert d == {"vbat_V": 26.0}
