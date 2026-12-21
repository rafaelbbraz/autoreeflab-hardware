"""Per-instrument configuration = contract map; Pico HAL importable and wired right; code in the MicroPython subset
(compiles with mpy-cross, no modules the Pico lacks)."""
import glob
import os
import re
import shutil
import subprocess

import pytest

import validate
from arl.tower_config import Tower, mcp_of_channel
from arl import startup

FIRMWARE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICO = sorted(glob.glob(os.path.join(FIRMWARE, "arl", "*.py")) + glob.glob(os.path.join(FIRMWARE, "arl", "drivers", "*.py"))
              + [os.path.join(FIRMWARE, "main.py"), os.path.join(FIRMWARE, "config_local_example.py")])
PC_ONLY = {"hal_fake.py", "fake_color.py"}        # run only on the PC (CPython)


def test_tower_channels_equal_the_contract_map():
    tmap = validate.tower_map()
    assert {c["channel"]: (c["name"], c["cell"]) for c in tmap["channels"]} == {k: (v[0], v[1]) for k, v in Tower.CHANNELS.items()}
    assert Tower.PUMPS_PER_CELL == tmap["pumps_per_cell"] == 1
    assert Tower.N_DRAWERS == tmap["drawers"]
    ext = {c["channel"] for c in tmap["channels"] if c["external_bottle"]}
    assert ext == {k for k, v in Tower.CHANNELS.items() if v[2] in ("hcl", "tris", "standard")} == {4, 12, 29, 30}


def test_fluorometer_channels_equal_the_contract_map():
    from arl.fluorometer_config import Fluorometer
    fmap = validate.fluorometer_map()
    assert {c["channel"]: (c["name"], c["type"]) for c in fmap["channels"]} == \
        {k: (v[0], v[2]) for k, v in Fluorometer.CHANNELS.items()}
    assert Fluorometer.PUMPS_PER_CELL == fmap["pumps"] == 1
    assert set(Fluorometer.UL_S) == {c["channel"] for c in fmap["channels"]}


def test_each_mini_has_its_2_bits():
    used = set()
    for k in range(1, 31):
        chip, port, b1, b2 = mcp_of_channel(k)
        assert 0 <= chip < len(Tower.MCP23017) and b2 == b1 + 1
        for b in (b1, b2):
            assert (chip, port, b) not in used
            used.add((chip, port, b))
    with pytest.raises(ValueError):
        mcp_of_channel(33)


class FakeI2C:
    def __init__(self):
        self.regs = {}
        self.writes = []

    def writeto_mem(self, addr, reg, buf):
        self.regs[(addr, reg)] = buf[0]
        self.writes.append((addr, reg, buf[0]))

    def writeto(self, addr, buf):
        self.writes.append((addr, None, buf[0]))


def test_hal_pico_drives_the_right_mini_and_switches_everything_off():
    from arl.hal_pico import HalPico
    cfg = startup.config("tower")
    i2c = FakeI2C()
    hal = HalPico(cfg, i2c=i2c)
    assert all(i2c.regs[(a, r)] == 0 for a in cfg.MCP23017 for r in (0x00, 0x01, 0x14, 0x15))   # all outputs, at 0
    hal.pump(2, 1)                            # channel 2 = K1 position 3 → board U2 (0x21), port A, bits 6/7 → IN a = 1 (forward)
    assert i2c.regs[(0x21, 0x14)] == 0b0100_0000
    hal.pump(2, -1)                           # reverse: IN a = 0, IN b = 1
    assert i2c.regs[(0x21, 0x14)] == 0b1000_0000
    hal.pump(6, 1)                            # channel 6 = K2 position 0 → board U1 (0x20), port B, bits 0/1
    assert i2c.regs[(0x20, 0x15)] == 0b01 and i2c.regs[(0x21, 0x14)] == 0b1000_0000
    hal.pump(29, 1)                           # channel 29 = K8 position 2 → board U2 (0x21), port B, bits 4/5
    assert i2c.regs[(0x21, 0x15)] == 0b0001_0000
    hal.pump(30, 1)                           # channel 30 (standard) = K8 position 0 → board U2 (0x21), port B, bits 0/1
    assert i2c.regs[(0x21, 0x15)] == 0b0001_0001
    hal.stirrer("t", 0.5)
    assert hal.pwm["t"].duty_u16() == 32767
    hal.all_off()
    assert all(i2c.regs[(a, r)] == 0 for a in cfg.MCP23017 for r in (0x14, 0x15)) and hal.pwm["t"].duty_u16() == 0
    assert hal.leak() is True                 # pull-up with no loop wired = open (safe)
    with pytest.raises(OSError):
        hal.mass_g("t")                       # no cal.json: does not invent a mass


@pytest.mark.parametrize("path", PICO, ids=lambda p: os.path.relpath(p, FIRMWARE))
def test_only_modules_micropython_has(path):
    if os.path.basename(path) in PC_ONLY:
        return
    forbidden = r"^\s*(from|import)\s+(typing|dataclasses|abc|__future__|collections|threading|asyncio|pathlib|zlib|re|struct|enum)\b"
    src = open(path, encoding="utf-8").read()
    assert not re.search(forbidden, src, re.M), path
    assert ":=" not in src


MPY = shutil.which("mpy-cross") or os.path.join(os.path.dirname(FIRMWARE), ".venv", "bin", "mpy-cross")


@pytest.mark.skipif(not os.path.exists(MPY), reason="mpy-cross not installed (pip install mpy-cross in the venv)")
@pytest.mark.parametrize("path", PICO, ids=lambda p: os.path.relpath(p, FIRMWARE))
def test_compiles_with_mpy_cross(path, tmp_path):
    r = subprocess.run([MPY, "-o", str(tmp_path / "x.mpy"), path], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_ads1220_configures_and_converts():
    import machine
    from arl.drivers.ads1220 import ADS1220, counts_of
    spi = machine.SPI(0, polarity=0, phase=1)
    adc = ADS1220(spi, machine.Pin(17, machine.Pin.OUT, value=1), machine.Pin(20, machine.Pin.IN), 3.3)
    assert spi.writes[0] == b"\x06"                         # RESET
    assert spi.writes[1] == bytes([0x40 | (1 << 2) | 2, 0x00, 0xC0, 0x00])   # reg 1–3: 20 SPS, VREF = AVDD
    spi.response = bytes([0x40, 0x00, 0x00])                # 2^22 counts = half of the positive scale
    assert abs(adc.read_V(1) - 1.65) < 1e-9
    assert spi.writes[-2] == bytes([0x40, 0x91, 0x08])      # MUX AIN1–AVSS, PGA off, START
    assert counts_of(b"\xff\xff\xff") == -1 and counts_of(b"\x80\x00\x00") == -(1 << 23)


def test_fluorometer_hal_pico_follows_c6():
    from arl.hal_pico import HalPico
    cfg = startup.config("fluorometer")
    assert {v[0] for v in cfg.CHANNELS.values()} == {"waste", "sample", "OPA", "ammonium standard", "RO"}
    pins = [p for pair in cfg.PINS_MINI.values() for p in pair] + list(cfg.PIN_LED.values()) + \
        [cfg.PIN_SCK, cfg.PIN_MOSI, cfg.PIN_MISO, cfg.PIN_CS, cfg.PIN_DRDY]
    assert len(pins) == len(set(pins)) and all(0 <= p <= 28 for p in pins)   # RP2040 GPIO, no repeats
    hal = HalPico(cfg, i2c=FakeI2C())
    hal.pump(3, 1)
    assert [p.value() for p in hal.pins_mini[3]] == [1, 0]
    hal.fluor_led("uv", True)
    hal.fluor_led("blue", True)                              # lighting one switches the other off
    assert hal.pins_led["uv"].value() == 0 and hal.pins_led["blue"].value() == 1
    assert hal.opt101_V(0) == 0.0                            # the fake SPI answers 0 counts
    hal.all_off()
    assert all(p.value() == 0 for pair in hal.pins_mini.values() for p in pair) and hal.pins_led["blue"].value() == 0


def test_each_pair_board_has_2_neighbouring_cassettes():
    """Each MCP23017 sits on a board between 2 neighbouring cassettes on the crown (angles from torre.scad, D4)."""
    from arl.tower_config import BOARD_OF_CASSETTE, CAS_K
    ang = {"K1": 70.5, "K2": -46.5, "K3": -7.5, "K4": 109.5, "K5": 148.5, "K6": 187.5, "K7": 226.5, "K8": 31.5}
    per_chip = {}
    for cas, (chip, port) in BOARD_OF_CASSETTE.items():
        per_chip.setdefault(chip, {})[port] = cas
    assert sorted(per_chip) == [0, 1, 2, 3]
    for chip, d in per_chip.items():
        a, b = ang[d["A"]], ang[d["B"]]
        assert 38 < (a - b) % 360 < 40          # A = counter-clockwise, 39° ahead of B
    for cas, channels in CAS_K.items():
        chips = {mcp_of_channel(k)[0] for k in channels}
        assert chips == {BOARD_OF_CASSETTE[cas][0]}


def test_status_led_shows_ready_working_and_alarm():
    from arl.status_led import pattern
    assert all(pattern(False, False, t) for t in (0, 500, 1500))            # ready: steady
    assert pattern(False, True, 0) and not pattern(False, True, 1000)          # working: 1 s
    assert pattern(True, True, 0) and not pattern(True, False, 200)            # alarm: 0.2 s, beats the rest
    from arl.hal_fake import HalFake
    h = HalFake(startup.config("tower"))
    h.status_led(True)
    assert h.status_led_on is True


def test_board_test_finds_what_is_missing():
    from arl import board_test
    from arl.hal_fake import HalFake
    cfg = startup.config("tower")
    everything = list(cfg.MCP23017) + [cfg.TCA9548A, cfg.EZO_PH, cfg.EZO_EC]
    channel = [cfg.NAU7802, cfg.AS7341]
    h = HalFake(cfg)
    f = board_test.run(h, cfg, lambda: everything, lambda c: channel, lambda ms: None, log=lambda m: None, led_ms=100)
    assert f == [], f
    without_u3 = [a for a in everything if a != 0x22]
    f = board_test.run(HalFake(cfg), cfg, lambda: without_u3, lambda c: channel, lambda ms: None, log=lambda m: None, led_ms=100)
    assert len(f) == 1 and "U3" in f[0]


# ---- NEXT.md step 7: every Pico W kind is standalone --------------------------------------------------------------
def _pins(cfg):
    used = []
    for name in ("PIN_SDA", "PIN_SCL") if cfg.I2C_ID is not None else ():
        used.append(getattr(cfg, name))
    for name in ("PIN_ONEWIRE", "PIN_LEAK", "PIN_DOCK", "PIN_SCK", "PIN_MOSI", "PIN_MISO", "PIN_CS", "PIN_DRDY",
                 "RS485_TX", "RS485_RX", "RS485_DIR"):
        if getattr(cfg, name, None) is not None:
            used.append(getattr(cfg, name))
    used += list(getattr(cfg, "PIN_STIRRER", {}).values()) + list(getattr(cfg, "PIN_LED", {}).values())
    for a, b in getattr(cfg, "PINS_MINI", {}).values():
        used += [a, b]
    used += [p for p, _ in getattr(cfg, "SIGNALS", {}).values()]
    return used


@pytest.mark.parametrize("kind", ["tower", "probes", "fluorometer", "power-box"])
def test_every_kind_has_a_reset_button_and_status_led_on_free_pins(kind):
    cfg = startup.config(kind)
    assert cfg.DEV == kind and cfg.MODEL
    used = _pins(cfg)
    assert cfg.PIN_RESET_BUTTON not in used and cfg.PIN_STATUS_LED not in used
    assert cfg.PIN_RESET_BUTTON != cfg.PIN_STATUS_LED
    assert len(used) == len(set(used)), "two functions on the same pin"


def test_hal_pico_power_box_reads_the_signals_and_skips_i2c():
    from arl.hal_pico import HalPico
    cfg = startup.config("power-box")
    hal = HalPico(cfg)
    assert hal.i2c is None
    hal.pins_signal[2].value(1)
    assert hal.signal(2) == 1 and hal.signal(5) == 0
    assert hal.battery() == {}                       # the DRS does not answer on the PC: no key, nothing invented
    assert hal._drs.uart.writes and hal._drs.uart.baudrate == 115200
