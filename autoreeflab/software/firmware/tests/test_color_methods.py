"""Steps 5 and 6 (NEXT.md): the color methods (cell c) and the Ca/Mg titrations with a color endpoint (cell t) run by
the local executor from the contract's own example protocols, against the fake HAL chemistry (arl/fake_color.py).
Every event is validated against the contract. When the Rust calc is built (calc/target/release/arl-calc), the events
also go through it: the value it computes must match the fake sump within its uncertainty."""
import copy
import json
import math
import os
import subprocess

import pytest

import validate
from arl.executor import check_protocol
from test_executor import Tower, valid

EXAMPLES = os.path.join(os.path.dirname(validate.__file__), "examples", "valid")
CALC = os.path.join(os.path.dirname(os.path.dirname(validate.__file__)), "calc", "target", "release", "arl-calc")
COLOR = {"po4-color": ("po4", "f8"), "no3-color": ("no3", "f5"), "si-color": ("si", "f8"), "k-turbidity": ("k", "f7"),
         "iodine-color": ("iodine", "f6")}


def proto(name):
    with open(os.path.join(EXAMPLES, "proto_%s.json" % name.replace("-", "_"))) as f:
        return json.load(f)


def calc(command, data):
    p = subprocess.run([CALC, command], input=json.dumps(data), capture_output=True, text=True, timeout=60)
    out = json.loads(p.stdout)
    assert p.returncode == 0, out
    return out


def tower(path):
    path.mkdir(parents=True, exist_ok=True)
    return Tower(path)


def run(tmp_path, name, **water):
    tw = tower(tmp_path)
    tw.hal.water.update(water)
    tw.ex.start(proto(name))
    assert tw.ex.run() == "completed", [(e["body"].get("to"), e["body"].get("reason")) for e in tw.events() if e["type"] == "state"]
    evs = tw.events()
    valid(evs)
    return tw, evs


def readings(evs, step, key):
    return [e["body"]["data"][key] for e in evs
            if e["type"] == "reading" and (e["body"].get("step") or "").split(".")[0] == step and key in e["body"]["data"]]


def absorbance(evs, channel):
    b, c = readings(evs, "blank", "as7341_" + channel), readings(evs, "color", "as7341_" + channel)
    assert len(b) == 3 and len(c) == 3, (b, c)
    return -math.log10((sum(c) / 3) / (sum(b) / 3))


@pytest.mark.parametrize("name", sorted(COLOR))
def test_color_protocol_runs_and_the_color_follows_the_sump(tmp_path, name):
    parameter, channel = COLOR[name]
    _, low = run(tmp_path / "low", name, **{parameter: 0.0})
    tw, high = run(tmp_path / "high", name)
    doses = {e["body"]["step"]: e for e in high if e["type"] == "dose"}
    assert doses["sample"]["cell"] == "c" and doses["sample"]["body"]["channel"] == 13
    for st in proto(name)["steps"]:
        if st["type"] == "dose":
            assert abs(doses[st["id"]]["body"]["mass_g"] - st["mass_g"]) <= max(0.005, 0.05 * st["mass_g"]) + 1e-9, st["id"]
    a0, a1 = absorbance(low, channel), absorbance(high, channel)
    assert 0 < a0 < 0.05, ("reagent blank only", a0)          # nothing in the water: only the reagents' own color
    assert a1 > a0 + 0.01, (name, a0, a1)                     # the sump's analyte colors the cell (PO4 0.06 ppm: ~0.017)
    assert not tw.hal.leds.get("c"), "the LED goes off after each reading"
    blank = readings(high, "blank", "as7341_" + channel)
    assert all(abs(v / blank[0] - 1) < 0.01 for v in blank), "the blank readings agree"


def test_absorbance_grows_linearly_with_phosphate(tmp_path):
    a = [absorbance(run(tmp_path / str(i), "po4-color", po4=c)[1], "f8") for i, c in enumerate((0.0, 0.1, 0.2, 0.4))]
    slopes = [(a[i] - a[0]) / c for i, c in ((1, 0.1), (2, 0.2), (3, 0.4))]
    assert max(slopes) / min(slopes) < 1.05, slopes                # Beer–Lambert: linear
    assert 0.25 < slopes[0] < 0.35, slopes                         # ~0.29 per ppm at 680 nm (chem.rs, ESTIMATED)


def test_reading_before_the_reaction_time_is_weaker(tmp_path):
    p = proto("po4-color")
    short = copy.deepcopy(p)
    for st in short["steps"]:
        if st.get("id") == "react":
            st["s"] = 60                                            # 1 min instead of 15
    tw = tower(tmp_path / "short")
    tw.hal.water["po4"] = 0.4
    tw.ex.start(short)
    assert tw.ex.run() == "completed"
    _, full = run(tmp_path / "full", "po4-color", po4=0.4)
    assert absorbance(tw.events(), "f8") < 0.5 * absorbance(full, "f8")


def ratios(evs):
    return [(e["body"]["iter"], e["body"]["data"]["as7341_f5"] / e["body"]["data"]["as7341_f7"]) for e in evs
            if e["type"] == "reading" and e["body"].get("step") == "titrate.2"]


@pytest.mark.parametrize("name", ["ca-titration", "mg-titration"])
def test_titration_turns_and_stops_after_the_change(tmp_path, name):
    tw, evs = run(tmp_path, name)
    r = ratios(evs)
    step = next(s for s in proto(name)["steps"] if s.get("id") == "titrate")
    turned = next(i for i, v in r if abs(v / r[0][1] - 1) >= step["delta_rel"])
    assert turned >= 2, "the pre-dose stops before the endpoint"
    assert r[-1][0] - turned == step["after_steps"], (turned, r[-1])
    assert r[0][1] < 0.4 and r[-1][1] > 1.0, (r[0], r[-1])            # wine red → blue
    titrant = {e["body"]["channel"] for e in evs if e["type"] == "dose" and (e["body"]["step"] or "").startswith("titrate")}
    assert titrant == {step["substeps"][0]["channel"]}
    assert all(e["cell"] == "t" for e in evs if e["type"] == "dose")


def test_titration_without_metal_never_turns_and_aborts_with_rinse(tmp_path):
    tw = Tower(tmp_path)
    tw.hal.water["ca"] = 0.0
    tw.ex.start(proto("ca-titration"))
    assert tw.ex.run() == "aborted"
    evs = tw.events()
    valid(evs)
    failed = [e["body"] for e in evs if e["type"] == "state" and e["body"]["to"] == "failed"]
    assert failed and "color_change" in failed[0]["reason"], failed


def test_times_repeat_reads_exactly_max_steps(tmp_path):
    _, evs = run(tmp_path, "iodine-color")
    assert [e["body"]["iter"] for e in evs if e["type"] == "reading" and e["body"]["step"] == "blank.0"] == [0, 1, 2]


def test_color_change_without_ratio_does_not_start():
    p = proto("ca-titration")
    for st in p["steps"]:
        st.pop("ratio", None)
    with pytest.raises(ValueError):
        check_protocol(p)


# ------------------------------------------------------------------------------------- through the Rust calc
needs_calc = pytest.mark.skipif(not os.path.exists(CALC), reason="calc not built (cargo build --release in ../calc)")


@needs_calc
def test_firmware_po4_runs_through_color_curve_and_color(tmp_path):
    standards = [{"conc": c, "events": run(tmp_path / ("s%d" % i), "po4-color", po4=c)[1]}
                 for i, c in enumerate((0.0, 0.05, 0.1, 0.2, 0.4))]
    curve = calc("color-curve", {"parameter": "po4", "unit": "ppm", "channel": "f8", "standards": standards})
    assert curve["quality"] == "ok", curve["warnings"]
    _, evs = run(tmp_path / "run", "po4-color", po4=0.13)
    r = calc("color", {"parameter": "po4", "unit": "ppm", "channel": "f8", "events": evs, "curve": curve["curve"]})
    assert abs(r["value"] - 0.13) <= r["k"] * r["u"] + 0.003, r


@needs_calc
def test_firmware_ca_and_mg_runs_through_the_calc(tmp_path):
    _, ca_evs = run(tmp_path / "ca", "ca-titration", ca=440.0, mg=1350.0)
    ca = calc("ca", {"titrant": {"c_mol_kg": 0.05}, "events": ca_evs, "n_mc": 200})
    assert abs(ca["value"] - 440.0) <= 2 * ca["u"] + 2.0, ca
    _, mg_evs = run(tmp_path / "mg", "mg-titration", ca=440.0, mg=1350.0)
    mg = calc("mg", {"titrant": {"c_mol_kg": 0.1}, "events": mg_evs, "n_mc": 200,
                     "calcium": {"value": ca["value"], "u": ca["u"]}})
    assert abs(mg["value"] - 1350.0) <= 2 * mg["u"] + 5.0, mg
