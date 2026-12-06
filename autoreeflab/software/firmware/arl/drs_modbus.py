# drs_modbus.py — T217: leitura da fonte com nobreak Mean Well DRS-480-24 por Modbus RTU (RS-485), no Pico dos avisos.
# Fonte: manual da DRS-240/480 (cad/c8_central/datasheets/DRS-240-480-manual.pdf, p. 37–44 do manual; lido como imagem
# no T216): RJ45 da DRS, DA = pino 7, DB = pino 6, GND_AUX = pino 8; 115 200 bit/s 8N1; endereço 0x80 + A1A0 (0x83 sem
# nada ligado); registradores de entrada lidos pela função 4; valor real = lido × fator (SCALING_FACTOR 0x00C0; o manual
# dá ×0,01 para tensão e corrente e ×0,1 para temperatura). CRC-16 Modbus, byte baixo primeiro.
# O transceptor RS-485 de 3,3 V é half-duplex: o pino de direção vai a 1 para transmitir e volta a 0 para ouvir.

ENDERECO = 0x83
READ_VOUT, READ_IOUT, READ_TEMPERATURE_1 = 0x0060, 0x0061, 0x0062
FAULT_STATUS, CHG_STATUS, SYSTEM_STATUS = 0x0040, 0x00B8, 0x00C1
READ_VBAT, READ_IBAT, READ_BAT_TEMPERATURE = 0x00D3, 0x00D4, 0x00D5
# (registrador, fator, com sinal) — a corrente da bateria muda de sentido entre carga e descarga
LEITURAS = {"vbat_V": (READ_VBAT, 0.01, False), "ibat_A": (READ_IBAT, 0.01, True), "tbat_C": (READ_BAT_TEMPERATURE, 0.1, True),
            "vout_V": (READ_VOUT, 0.01, False), "iout_A": (READ_IOUT, 0.01, False)}
FAULT_BITS = {0: "ventoinha", 1: "temperatura", 2: "sobretensao", 3: "sobrecarga", 4: "curto", 5: "falta_de_rede", 6: "saida_desligada", 7: "temperatura_alta"}


def crc16(dados):
    crc = 0xFFFF
    for b in dados:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def quadro(endereco, funcao, registrador, valor):
    q = bytes([endereco, funcao, registrador >> 8, registrador & 0xFF, valor >> 8, valor & 0xFF])
    c = crc16(q)
    return q + bytes([c & 0xFF, c >> 8])


def resposta(dados, endereco, funcao):
    """confere endereço, função e CRC; devolve a lista de registradores de 16 bits (função 3/4)"""
    if len(dados) < 5 or crc16(dados[:-2]) != dados[-2] | (dados[-1] << 8):
        raise ValueError("CRC ou tamanho errado")
    if dados[0] != endereco:
        raise ValueError("outro endereço")
    if dados[1] == (funcao | 0x80):
        raise ValueError("exceção Modbus %d" % dados[2])
    if dados[1] != funcao or dados[2] != len(dados) - 5:
        raise ValueError("resposta fora do formato")
    return [(dados[3 + 2 * i] << 8) | dados[4 + 2 * i] for i in range(dados[2] // 2)]


def com_sinal(v):
    return v - 0x10000 if v & 0x8000 else v


def falhas(fault_status):
    return [n for b, n in FAULT_BITS.items() if fault_status & (1 << b)]


class DRS:
    """uart: objeto com write/read (machine.UART no Pico); dir_pino: Pin do transceptor (None = auto-direção)"""

    def __init__(self, uart, dir_pino=None, endereco=ENDERECO, dormir=None):
        self.uart, self.dir, self.end = uart, dir_pino, endereco
        self.dormir = dormir or (lambda ms: None)

    def _registro(self, reg, funcao=4):
        q = quadro(self.end, funcao, reg, 1)
        if self.dir is not None:
            self.dir.value(1)
        self.uart.write(q)
        self.dormir(1)                         # 8 bytes a 115 200 bit/s ≈ 0,7 ms
        if self.dir is not None:
            self.dir.value(0)
        self.dormir(6)                         # o manual dá até 5 ms para a resposta
        r = self.uart.read(7) or b""
        return resposta(r, self.end, funcao)[0]

    def ler(self):
        """dicionário com vbat_V, ibat_A, tbat_C, vout_V, iout_A e as falhas; uma chave falha se o registrador não responder"""
        out = {}
        for nome, (reg, fator, sinal) in LEITURAS.items():
            try:
                v = self._registro(reg)
                out[nome] = round((com_sinal(v) if sinal else v) * fator, 3)
            except Exception:
                pass
        try:
            out["falhas"] = falhas(self._registro(FAULT_STATUS))
        except Exception:
            pass
        return out
