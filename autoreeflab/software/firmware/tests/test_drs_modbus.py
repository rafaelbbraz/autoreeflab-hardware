# test_drs_modbus.py — T217: the DRS Modbus checked against the example frames of the Mean Well manual
# (DRS-240/480, pp. 37–41 of the manual: cad/c8_energia/datasheets/DRS-240-480-manual.pdf).
import pytest
from arl import drs_modbus as M


@pytest.mark.parametrize("q, crc", [
    ("83 03 00 80 00 06", "DA 02"),          # read 0x0080–0x0085 (MFR_ID) — p. 37
    ("83 04 00 60 00 01", "2F F6"),          # read READ_VOUT — p. 37
    ("83 06 00 00 00 01", "56 28"),          # write OPERATION = on — p. 38
    ("83 06 00 20 15 E0", "99 3A"),          # VOUT_SET = 56 V — p. 40
    ("83 03 00 20 00 01", "9B E2"),          # read VOUT_SET — p. 41
])
def test_crc_of_the_manual_frames(q, crc):
    b = bytes.fromhex(q)
    c = M.crc16(b)
    assert bytes([c & 0xFF, c >> 8]) == bytes.fromhex(crc)
    if q.startswith("83 04") or q.startswith("83 03 00 20"):
        reg = int(q[6:11].replace(" ", ""), 16)
        assert M.frame(0x83, b[1], reg, 1) == b + bytes.fromhex(crc)


def test_manual_response_55V():
    r = bytes.fromhex("83 04 02 15 7C CE 5F")      # p. 38: 0x157C = 5 500 → 55.00 V
    assert M.response(r, 0x83, 4) == [0x157C]


def test_manual_example_that_does_not_add_up():
    # p. 41: the VOUT_SET read response shows as 83 03 01 15E0 0574 ("1 byte" followed by 2 data bytes);
    # the CRC 0x0574 matches neither count 1 nor 2: a manual error. The 55 V response (p. 38) matches.
    for count in (1, 2):
        c = M.crc16(bytes([0x83, 0x03, count, 0x15, 0xE0]))
        assert bytes([c & 0xFF, c >> 8]) != bytes.fromhex("05 74")


def test_bad_response_is_rejected():
    with pytest.raises(ValueError):
        M.response(bytes.fromhex("83 04 02 15 7C CE 5E"), 0x83, 4)    # wrong CRC
    with pytest.raises(ValueError):
        M.response(bytes.fromhex("83 04 02 15 7C CE 5F"), 0x82, 4)    # another address
    exc = bytes([0x83, 0x84, 0x02]); c = M.crc16(exc)
    with pytest.raises(ValueError, match="exception"):
        M.response(exc + bytes([c & 0xFF, c >> 8]), 0x83, 4)


class FakeUart:
    """answers like the DRS: reads the frame, returns the requested register"""
    def __init__(self, regs): self.regs, self.out, self.written = regs, b"", []
    def write(self, q):
        self.written.append(q); reg = (q[2] << 8) | q[3]
        if reg in self.regs:
            v = self.regs[reg] & 0xFFFF; r = bytes([0x83, 4, 2, v >> 8, v & 0xFF]); c = M.crc16(r)
            self.out = r + bytes([c & 0xFF, c >> 8])
        else:
            self.out = b""
    def read(self, n): s, self.out = self.out, b""; return s


class Pin:
    def __init__(self): self.hist = []
    def value(self, v): self.hist.append(v)


def test_full_reading_with_sign_and_faults():
    u = FakeUart({M.READ_VBAT: 2656, M.READ_IBAT: -312, M.READ_BAT_TEMPERATURE: 254, M.READ_VOUT: 2730, M.READ_IOUT: 287,
                  M.FAULT_STATUS: 1 << 5})
    p = Pin(); d = M.DRS(u, p).read()
    assert d == {"vbat_V": 26.56, "ibat_A": -3.12, "tbat_C": 25.4, "vout_V": 27.3, "iout_A": 2.87, "faults": ["mains_failure"]}
    assert p.hist[:2] == [1, 0]                            # transmits and goes back to listening
    assert all(q[1] == 4 and len(q) == 8 for q in u.written)


def test_register_that_does_not_answer_is_left_out():
    d = M.DRS(FakeUart({M.READ_VBAT: 2600})).read()
    assert d == {"vbat_V": 26.0}
