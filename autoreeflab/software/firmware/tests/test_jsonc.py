"""CRC-32 e JSON canônico do firmware = os do contrato (validar.py / zlib)."""
import json
import os
import random
import zlib

import pytest

import validar
from arl import jsonc

EXEMPLOS = os.path.join(validar.AQUI, "exemplos", "validos")
MSGS = sorted(f for f in os.listdir(EXEMPLOS) if f.startswith("msg_"))


def test_crc32_igual_ao_zlib():
    r = random.Random(3)
    for n in (0, 1, 7, 64, 1000):
        b = bytes(r.getrandbits(8) for _ in range(n))
        assert jsonc.crc32(b) == zlib.crc32(b)
    assert jsonc.crc_texto("") == "00000000"


@pytest.mark.parametrize("arq", MSGS)
def test_canonico_e_crc_de_todos_os_exemplos(arq):
    m = json.load(open(os.path.join(EXEMPLOS, arq), encoding="utf-8"))
    for linha in (json.dumps(m, separators=(",", ":"), ensure_ascii=False),       # como o Edge manda
                  json.dumps(dict(reversed(list(m.items()))), indent=2),           # outra ordem, espaços, \u escapado
                  json.dumps(m, ensure_ascii=True)):
        v, can = jsonc.ler(linha)
        assert v == m
        assert can == validar.canon(m)
        assert jsonc.crc_texto(can) == m["crc"]


def test_numero_guarda_o_texto_original():
    # no RP2040 o float é de 32 bits: reescrever 0.0204 a partir dele poderia mudar o texto. O canônico usa o texto.
    v, can = jsonc.ler('{"a":1.10,"b":0.0204,"c":-3,"d":2.5e-05,"crc":"x"}')
    assert can == '{"a":1.10,"b":0.0204,"c":-3,"d":2.5e-05}'
    assert v["d"] == 2.5e-05 and v["crc"] == "x"


def test_saida_do_firmware_tem_crc_que_o_contrato_aceita():
    m = {"v": "1.1", "dev": "torre", "seq": 3, "tipo": "tel", "celula": "t", "t_ms": 12,
         "dados": {"ph_mV": 142.7, "massa_g": 0.0204, "temperatura_C": 25.0, "x": 5e-05, "nome": "água \"ok\"\n"}}
    linha = jsonc.assinar(m)
    d = json.loads(linha)
    assert validar.crc_ok(d) and validar.erros("mensagem", d) == []
    assert linha == json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False)   # canônico + crc


def test_numero_e_o_repr_do_python():
    r = random.Random(1)
    for _ in range(50000):
        x = r.uniform(-1, 1) * 10 ** r.uniform(-7, 6)
        s = jsonc.numero(x)
        assert json.dumps(json.loads(s)) == s, (x, s)
        assert abs(float(s) - x) <= abs(x) * 1e-5 + 1e-12
    assert jsonc.numero(8.0) == "8.0" and jsonc.numero(5e-05) == "5e-05" and jsonc.numero(0.0001) == "0.0001"
    assert jsonc.numero(True) == "true" and jsonc.numero(7) == "7"


@pytest.mark.parametrize("ruim", ["", "{", '{"a":}', '{"a":1,}', "[1 2]", '{"a":1}x', '{"a":"\x01"}', '{"a":1,"a":2}',
                                  "nulo", b"\xff\xfe"])
def test_json_ruim_e_recusado(ruim):
    with pytest.raises(jsonc.ErroJSON):
        jsonc.ler(ruim)


def test_texto_com_escapes_e_unicode():
    s = 'pH "ok"\\ \n\t\x02 é ☃ 𝄞'
    linha = json.dumps({"s": s}, ensure_ascii=True)
    v, can = jsonc.ler(linha)
    assert v["s"] == s
    assert can == json.dumps({"s": s}, ensure_ascii=False, separators=(",", ":"))
