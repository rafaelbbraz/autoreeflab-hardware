"""Step 11 (NEXT.md, STANDARDS_PROPOSAL.md): channel 30 = the ARL-P1 mixed standard (500 mL external bottle, mini at K8
j = 0, cell c only). Its interlocks, and the contract's `<parameter>-curve` / `<parameter>-check` protocols run by the
local executor against the fake HAL, where the standard bottle holds ARL-P1 (fake_color.STANDARD). Every event is
validated against the contract; with the Rust calc built, `color-curve` accepts each curve and `color-check` passes the
weekly check (and fails it when the standard has degraded)."""
import json
import math
import os
import subprocess

import pytest

import validate
from arl import fake_color as FC
from arl.safety import Interlock
from arl.tower_config import Tower as TowerConfig, mcp_of_channel
from conftest import reply_of
from test_executor import Tower, valid

EXAMPLES = os.path.join(os.path.dirname(validate.__file__), "examples", "valid")
CALC = os.path.join(os.path.dirname(os.path.dirname(validate.__file__)), "calc", "target", "release", "arl-calc")
needs_calc = pytest.mark.skipif(not os.path.exists(CALC), reason="calc not built (cargo build --release in ../calc)")
PARAMETERS = ["po4", "no3", "si", "k", "iodine"]
ARL_P1 = {"po4": 2.00, "no3": 10.0, "si": 10.0, "k": 125.0, "iodine": 0.60}


def proto(name):
    with open(os.path.join(EXAMPLES, "proto_%s.json" % name.replace("-", "_"))) as f:
        return json.load(f)


def calc(command, data):
    p = subprocess.run([CALC, command], input=json.dumps(data), capture_output=True, text=True, timeout=60)
    out = json.loads(p.stdout)
    assert p.returncode == 0, out
    return out


def run(path, name, standard=None, tower=None):
    path.mkdir(parents=True, exist_ok=True)
    tw = tower or Tower(path)
    if standard:
        tw.hal.standard.update(standard)
    n0 = len(tw.events())
    tw.ex.start(proto(name))
    assert tw.ex.run() == "completed", [(e["body"].get("to"), e["body"].get("reason")) for e in tw.events() if e["type"] == "state"]
    evs = tw.events()[n0:]
    valid(evs)
    return tw, evs


def point_of(e):
    return (e["body"].get("step") or "").split("_")[0]


def absorbance(evs, point, channel):
    def counts(step):
        return [e["body"]["data"]["as7341_" + channel] for e in evs if e["type"] == "reading"
                and (e["body"].get("step") or "").split(".")[0] == "%s_%s" % (point, step)]
    b, c = counts("blank"), counts("color")
    assert len(b) == len(c) == 3, (point, b, c)
    return -math.log10(sum(c) / sum(b))


# ------------------------------------------------------------------------------------------- channel 30 on the tower
def test_channel_30_is_the_standard_on_k8_position_0():
    assert TowerConfig.CHANNELS[30] == ("standard C", "c", "standard")
    assert TowerConfig.STANDARD == {"c": 30}
    assert mcp_of_channel(30) == (1, "B", 0, 1)                 # board U2 (0x21), port B, bits 0/1
    assert TowerConfig.MAX_DOSE_G["standard"] <= 2.5 and TowerConfig.PURGE_G_OF["standard"] == 0.5


def test_the_standard_never_doses_in_cell_t(assemble):
    n, hal, h = assemble()
    e = reply_of(h.cmd("dose", {"cell": "t", "channel": 30, "mass_g": 0.5}))
    assert e["type"] == "err" and e["code"] == "format" and hal.history == []


def test_a_standard_dose_above_the_ceiling_is_refused(assemble):
    n, hal, h = assemble()
    e = reply_of(h.cmd("dose", {"cell": "c", "channel": 30, "mass_g": 3.0}))
    assert e["type"] == "err" and e["code"] == "limit" and hal.history == []
    ok = reply_of(h.cmd("dose", {"cell": "c", "channel": 30, "mass_g": 0.25, "tolerance_g": 0.005}))
    assert ok["type"] == "ack" and abs(ok["res"]["mass_g"] - 0.25) <= 0.005, ok


def test_the_standard_line_purge_spends_half_a_gram(assemble):
    n, hal, h = assemble()
    assert reply_of(h.cmd("purge", {"cell": "c", "channel": 30, "times": 1}))["type"] == "ack"
    assert 0.4 <= hal.pumped[30] <= 0.6, hal.pumped                # 0.5 g ± the purge tolerance (20 %)
    assert reply_of(h.cmd("purge", {"cell": "c", "times": 1}))["type"] == "ack"
    assert hal.pumped[13] >= 1.6                                  # the sample line keeps its 2 g (± 20 %)


def test_a_jammed_standard_mini_stops_at_its_ceiling(assemble):
    n, hal, h = assemble(flow={"standard": 0.0})
    e = reply_of(h.cmd("dose", {"cell": "c", "channel": 30, "mass_g": 1.0}))
    assert e["code"] == "interlock" and "pump_time" in e["msg"] and not hal.any_on()


# ------------------------------------------------------------------------------------------------- curve protocols
@pytest.mark.parametrize("parameter", PARAMETERS)
def test_curve_runs_blank_four_points_and_the_middle_again(tmp_path, parameter):
    p = proto("%s-curve" % parameter)
    channel = p["calc"]["channel"]
    tw, evs = run(tmp_path, "%s-curve" % parameter)
    std = [e for e in evs if e["type"] == "dose" and e["body"]["channel"] == 30]
    assert {(e["cell"], e["body"]["source"]) for e in std} == {("c", "standard")}
    assert [point_of(e) for e in std] == ["p1", "p2", "p3", "p4", "p5"]
    for e in std:
        assert abs(e["body"]["mass_g"] - e["body"]["requested_mass_g"]) <= 0.005 + 1e-9, e["body"]
    assert std[-1]["body"]["requested_mass_g"] in [e["body"]["requested_mass_g"] for e in std[:-1]]   # the middle, repeated
    tares = [e["body"]["data"]["mass_g"] for e in evs if e["type"] == "reading" and e["body"]["step"].endswith("_tare")]
    assert len(tares) == 6 and all(0 <= m <= 0.25 for m in tares), tares
    # Beer–Lambert on the standard's share of the cell: A − A(blank point) ∝ the standard mass
    a = {pt: absorbance(evs, pt, channel) for pt in ("p0", "p1", "p2", "p3", "p4", "p5")}
    g = {point_of(e): e["body"]["mass_g"] for e in std}
    slopes = [(a[pt] - a["p0"]) / g[pt] for pt in ("p1", "p2", "p3", "p4")]
    assert max(slopes) / min(slopes) < 1.08, slopes
    middle = next(point_of(e) for e in std if e["body"]["requested_mass_g"] == std[-1]["body"]["requested_mass_g"])
    assert abs(a["p5"] - a[middle]) / (a[middle] - a["p0"]) < 0.03, a
    assert not tw.hal.leds.get("c")
    if os.path.exists(CALC):
        out = calc("color-curve", {"parameter": parameter, "unit": "ppm", "channel": channel,
                                   "standard": {"conc": ARL_P1[parameter], "lot": "P1-TEST"}, "events": evs})
        assert out["acceptance"]["accepted"], out["acceptance"]
        assert len(out["points"]) == 6 and out["points"][5]["repeat_of"] == middle


@needs_calc
def test_weekly_check_passes_against_the_curve_and_fails_with_a_degraded_standard(tmp_path):
    tw, curve_evs = run(tmp_path / "tower", "po4-curve")
    std = {"conc": ARL_P1["po4"], "lot": "P1-TEST"}
    curve = calc("color-curve", {"parameter": "po4", "unit": "ppm", "channel": "f8", "standard": std, "events": curve_evs})
    assert curve["acceptance"]["accepted"], curve["acceptance"]
    _, check_evs = run(tmp_path / "tower", "po4-check", tower=tw)
    assert [point_of(e) for e in check_evs if e["type"] == "dose" and e["body"]["channel"] == 30] == ["p0"]
    ok = calc("color-check", {"parameter": "po4", "unit": "ppm", "channel": "f8", "standard": std, "events": check_evs,
                              "curve": curve["curve"]})
    assert ok["passed"] and abs(ok["recovery"] - 1) < 0.03, ok
    # the standard lost 15 % (evaporated the other way, contaminated, degraded): the check fails, the curve is not touched
    _, bad_evs = run(tmp_path / "bad", "po4-check", standard={"po4": ARL_P1["po4"] * 0.85})
    bad = calc("color-check", {"parameter": "po4", "unit": "ppm", "channel": "f8", "standard": std, "events": bad_evs,
                               "curve": curve["curve"]})
    assert not bad["passed"] and "out_of_tolerance" in bad["reasons"] and bad["recovery"] < 0.9, bad


def test_the_fake_standard_is_arl_p1():
    assert FC.STANDARD == ARL_P1


def test_the_standard_mini_obeys_one_pump_per_cell(assemble):
    n, hal, h = assemble()
    n.safety.pump_on(14)
    with pytest.raises(Interlock) as e:
        n.safety.pump_on(30)
    assert e.value.reason == "cell_busy" and set(hal.pumps) == {14}
    n.safety.all_off()


# ----------------------------------------------------------------------------------- monthly spike recovery (matrix)
@pytest.mark.parametrize("parameter", PARAMETERS)
def test_spike_run_doses_the_sample_then_sample_plus_standard(tmp_path, parameter):
    """`<parameter>-spike`: p0 = the method's sample point, p1 = the same with a known mass of ARL-P1. The fake HAL has
    no matrix effect, so `color-spike` recovers the whole addition and asks for no matrix factor."""
    p = proto("%s-spike" % parameter)
    channel = p["calc"]["channel"]
    assert p["calc"]["command"] == "color-spike" and p["calc"]["standard"]["reagent"] == "ARL-P1"
    tw, curve_evs = run(tmp_path, "%s-curve" % parameter)
    _, evs = run(tmp_path, "%s-spike" % parameter, tower=tw)
    std = [e for e in evs if e["type"] == "dose" and e["body"]["channel"] == 30]
    assert [e["body"]["step"] for e in std] == ["p1_standard"] and std[0]["cell"] == "c"
    samples = [e for e in evs if e["type"] == "dose" and e["body"]["step"].endswith("_sample")]
    assert [point_of(e) for e in samples] == ["p0", "p1"]
    assert absorbance(evs, "p1", channel) > absorbance(evs, "p0", channel)
    if os.path.exists(CALC):
        s = {"conc": ARL_P1[parameter], "lot": "P1-TEST"}
        curve = calc("color-curve", {"parameter": parameter, "unit": "ppm", "channel": channel, "standard": s, "events": curve_evs})
        assert curve["acceptance"]["accepted"], curve["acceptance"]
        out = calc("color-spike", {"parameter": parameter, "unit": "ppm", "channel": channel, "standard": s, "events": evs,
                                   "curve": curve["curve"]})
        assert out["method"] == "color-spike-1"
        assert abs(out["recovery"] - 1) <= out["k"] * out["u"] and out["passed"], out
        assert not out["matrix_factor"]["apply"] and out["reasons"] == [], out
