"""Firmware CRC-32 and canonical JSON = the contract ones (validate.py / zlib)."""
import json
import os
import random
import zlib

import pytest

import validate
from arl import jsonc

EXAMPLES = os.path.join(validate.HERE, "examples", "valid")
MSGS = sorted(f for f in os.listdir(EXAMPLES) if f.startswith("msg_"))


def test_crc32_equals_zlib():
    r = random.Random(3)
    for n in (0, 1, 7, 64, 1000):
        b = bytes(r.getrandbits(8) for _ in range(n))
        assert jsonc.crc32(b) == zlib.crc32(b)
    assert jsonc.crc_text("") == "00000000"


@pytest.mark.parametrize("name", MSGS)
def test_canonical_and_crc_of_every_example(name):
    m = json.load(open(os.path.join(EXAMPLES, name), encoding="utf-8"))
    for line in (json.dumps(m, separators=(",", ":"), ensure_ascii=False),       # compact, as the executor sends
                  json.dumps(dict(reversed(list(m.items()))), indent=2),           # another order, spaces, \u escaped
                  json.dumps(m, ensure_ascii=True)):
        v, can = jsonc.parse(line)
        assert v == m
        assert can == validate.canon(m)
        assert jsonc.crc_text(can) == m["crc"]


def test_number_keeps_the_original_text():
    # on the RP2040 the float is 32-bit: rewriting 0.0204 from it could change the text. The canonical form uses the text.
    v, can = jsonc.parse('{"a":1.10,"b":0.0204,"c":-3,"d":2.5e-05,"crc":"x"}')
    assert can == '{"a":1.10,"b":0.0204,"c":-3,"d":2.5e-05}'
    assert v["d"] == 2.5e-05 and v["crc"] == "x"


def test_firmware_output_has_a_crc_the_contract_accepts():
    m = {"v": "2.1", "dev": "tower", "seq": 3, "type": "tel", "cell": "t", "t_ms": 12,
         "data": {"ph_mV": 142.7, "mass_g": 0.0204, "temperature_C": 25.0, "x": 5e-05, "name": "w\u00e1ter \"ok\"\n"}}
    line = jsonc.sign(m)
    d = json.loads(line)
    assert validate.crc_ok(d) and validate.errors("message", d) == []
    assert line == json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False)   # canonical + crc


def test_number_is_python_repr():
    r = random.Random(1)
    for _ in range(50000):
        x = r.uniform(-1, 1) * 10 ** r.uniform(-7, 6)
        s = jsonc.number(x)
        assert json.dumps(json.loads(s)) == s, (x, s)
        assert abs(float(s) - x) <= abs(x) * 1e-5 + 1e-12
    assert jsonc.number(8.0) == "8.0" and jsonc.number(5e-05) == "5e-05" and jsonc.number(0.0001) == "0.0001"
    assert jsonc.number(True) == "true" and jsonc.number(7) == "7"


@pytest.mark.parametrize("bad", ["", "{", '{"a":}', '{"a":1,}', "[1 2]", '{"a":1}x', '{"a":"\x01"}', '{"a":1,"a":2}',
                                  "nul", b"\xff\xfe"])
def test_bad_json_is_rejected(bad):
    with pytest.raises(jsonc.JSONError):
        jsonc.parse(bad)


def test_text_with_escapes_and_unicode():
    s = 'pH "ok"\\ \n\t\x02 \u00e9 \u2603 \U0001d11e'
    line = json.dumps({"s": s}, ensure_ascii=True)
    v, can = jsonc.parse(line)
    assert v["s"] == s
    assert can == json.dumps({"s": s}, ensure_ascii=False, separators=(",", ":"))
