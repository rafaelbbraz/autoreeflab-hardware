"""Step 12 (NEXT.md): the fluorometer's methods (ammonia by OPA, chlorophyll in vivo) run by the local executor from
the contract's own example protocols, against the fake HAL fluorescence (arl/fake_fluor.py, mirror of calc/src/fluor.rs).
Every event is validated against the contract and has the shape `arl-calc fluor` reads (steps `blank.0` / `signal.0`,
`<m>_V`, `<m>_dark_V`, `<m>_signal_V`). When the Rust calc is built, standards run through the same protocol make the
curve (`fluor-curve`) and the run's value (`fluor`) matches the fake sump within its uncertainty."""
import json
import os
import subprocess

import pytest

import validate
from arl import startup
from arl.executor import Executor, check_protocol
from arl.hal_fake import HalFake
from arl.journal import Journal
from arl.timebase import TimeSync, parse_iso
from arl.transport import MemoryTransport

EXAMPLES = os.path.join(os.path.dirname(validate.__file__), "examples", "valid")
CALC = os.path.join(os.path.dirname(os.path.dirname(validate.__file__)), "calc", "target", "release", "arl-calc")
EDGE = "fluorometer-223344556677"
METHODS = {"nh3-opa": ("nh4", "ppm", "opa"), "chl-in-vivo": ("chlorophyll", "µg/L", "chl")}


def proto(name):
    with open(os.path.join(EXAMPLES, "proto_%s.json" % name.replace("-", "_"))) as f:
        return json.load(f)


class Fluorometer:
    """one fluorometer 'boot': config + fake HAL + journal + executor (fast minis so the test is quick)"""

    def __init__(self, tmp_path):
        tmp_path.mkdir(parents=True, exist_ok=True)
        cfg = startup.config("fluorometer")
        cfg.UL_S, cfg.DRAIN_S = {k: 1000.0 for k in range(1, 6)}, 5   # the drain empties the cuvette
        self.hal = HalFake(cfg)
        self.tr = MemoryTransport()
        self.core = startup.assemble(cfg, self.hal, self.tr)
        self.ts = TimeSync()
        self.ts.set_ms(parse_iso("2026-12-20T10:00:00Z"), "ntp")
        self.journal = Journal(str(tmp_path / "journal"), EDGE, self.ts)
        self.ex = Executor(self.core, self.tr, self.journal, str(tmp_path / "run.json"), now_ms=self.ts.now_ms)


def run(tmp_path, name, **water):
    f = Fluorometer(tmp_path)
    f.hal.water.update(water)
    f.ex.start(proto(name))
    assert f.ex.run() == "completed", [(e["body"].get("to"), e["body"].get("reason")) for e in f.journal.events() if e["type"] == "state"]
    evs = list(f.journal.events())
    assert not validate.errors("event", {"edge": EDGE, "events": evs})
    return f, evs


def signals(evs, step, ch):
    return [e["body"]["data"][ch + "_signal_V"] for e in evs
            if e["type"] == "reading" and (e["body"].get("step") or "").split(".")[0] == step and ch + "_signal_V" in e["body"]["data"]]


def calc(command, data):
    p = subprocess.run([CALC, command], input=json.dumps(data), capture_output=True, text=True, timeout=60)
    out = json.loads(p.stdout)
    assert p.returncode == 0, out
    return out


@pytest.mark.parametrize("name", list(METHODS))
def test_the_contract_protocols_carry_the_fluor_calc(name):
    p = proto(name)
    check_protocol(p)
    parameter, unit, ch = METHODS[name]
    assert p["calc"] == {"command": "fluor", "parameter": parameter, "unit": unit, "channel": ch}
    assert p["calibrations"] == ["curve-" + parameter]


@pytest.mark.parametrize("name", list(METHODS))
def test_runs_give_the_readings_the_calc_reads(tmp_path, name):
    _, evs = run(tmp_path, name)
    ch = METHODS[name][2]
    # the executor also records each dose_done as a `reading` of the dose step ({channel, volume_uL}): not the calc's
    reads = [e for e in evs if e["type"] == "reading" and ch + "_signal_V" in e["body"]["data"]]
    assert {e["body"]["step"] for e in evs if e["type"] == "reading"} - {"blank.0", "signal.0"} <= {"ro", "sample", "reagent"}
    assert [e["body"]["step"] for e in reads] == ["blank.0"] * 3 + ["signal.0"] * 3
    assert [e["body"]["iter"] for e in reads] == [0, 1, 2] * 2
    for e in reads:
        d = e["body"]["data"]
        assert set(d) == {ch + "_V", ch + "_dark_V", ch + "_signal_V"} and e["device"] == "fluorometer" and "cell" not in e
        assert abs(d[ch + "_V"] - d[ch + "_dark_V"] - d[ch + "_signal_V"]) < 2e-6
    assert all("volume_uL" in e["body"] and "mass_g" not in e["body"] for e in evs if e["type"] == "dose")


def test_ammonia_glows_after_the_opa_and_grows_with_the_ammonium(tmp_path):
    net = {}
    for nh4 in (0.02, 0.1):
        _, evs = run(tmp_path / str(nh4), "nh3-opa", nh4=nh4)
        b, s = signals(evs, "blank", "opa"), signals(evs, "signal", "opa")
        net[nh4] = sum(s) / 3 - sum(b) / 3
    assert net[0.1] > net[0.02] + 0.3, net


def test_chlorophyll_blank_is_the_ruby_and_the_signal_adds_the_cells(tmp_path):
    _, evs = run(tmp_path, "chl-in-vivo", chlorophyll=2.0)
    b, s = signals(evs, "blank", "chl"), signals(evs, "signal", "chl")
    assert all(abs(v - 0.31) < 0.005 for v in b), b
    assert abs(sum(s) / 3 - sum(b) / 3 - (0.004 + 0.06 * 2.0)) < 0.01


needs_calc = pytest.mark.skipif(not os.path.exists(CALC), reason="calc not built (cargo build --release in ../calc)")


@needs_calc
@pytest.mark.parametrize("name, standards, truth", [("nh3-opa", (0.0, 0.02, 0.05, 0.1, 0.2), 0.037),
                                                    ("chl-in-vivo", (0.0, 0.5, 1.0, 2.0, 4.0), 1.3)])
def test_firmware_runs_through_fluor_curve_and_fluor(tmp_path, name, standards, truth):
    parameter, unit, ch = METHODS[name]
    std = [{"conc": c, "events": run(tmp_path / ("s%d" % i), name, **{parameter: c})[1]} for i, c in enumerate(standards)]
    curve = calc("fluor-curve", {"parameter": parameter, "unit": unit, "channel": ch, "standards": std})
    assert curve["quality"] == "ok", curve["warnings"]
    _, evs = run(tmp_path / "run", name, **{parameter: truth})
    r = calc("fluor", {"parameter": parameter, "unit": unit, "channel": ch, "events": evs, "curve": curve["curve"]})
    assert r["method"] == "fluor-linear-1" and r["quality"] == "ok", r
    assert abs(r["value"] - truth) <= r["k"] * r["u"], r
