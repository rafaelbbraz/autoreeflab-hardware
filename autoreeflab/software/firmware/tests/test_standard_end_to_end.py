"""End to end for step 11: pc.py (the whole standalone tower in another process, fake HAL whose standard bottle holds
ARL-P1) claimed by a fake Core over real HTTP runs an iodine curve and then the weekly iodine check, both derived from the
contract's examples; every uploaded event is valid against the contract (the Core validates them the same way); with the
Rust calc built, `color-curve` accepts the curve from the uploaded events and `color-check` passes the check.

To keep the real-clock run short, the curve keeps the blank, the 1.0 and 2.0 g points and the repeated middle (1.0 g),
the rinses run 1 cycle, the waits are 1 s and the stirs 0.5 s (pc.py --fast makes the reactions ~500 × faster)."""
import copy
import json
import os
import subprocess
import urllib.parse
import urllib.request

import pytest
import utime

import validate
from fake_core import FakeCore
from tower_process import Tower, wait

EXAMPLES = os.path.join(os.path.dirname(validate.__file__), "examples", "valid")
CALC = os.path.join(os.path.dirname(os.path.dirname(validate.__file__)), "calc", "target", "release", "arl-calc")


def example(name):
    with open(os.path.join(EXAMPLES, name)) as f:
        return json.load(f)


def short(p, name, keep_points):
    p = copy.deepcopy(p)
    p["protocol"] = name
    steps = []
    for s in p["steps"]:
        point = s["id"].split("_")[0]
        if point.startswith("p") and point not in keep_points:
            continue
        if s["id"].endswith("_rinse_after"):
            continue                       # the next point's RO rinse cleans the vial (the reagents left are < 1 mg)
        if s["type"] == "rinse":
            s["cycles"] = 1
        if s["type"] == "wait":
            s["s"] = 1
        if s["type"] == "stir" and "s" in s:
            s["s"] = 0.5
        steps.append(s)
    p["steps"] = steps
    assert validate.is_valid("protocol", p), validate.errors("protocol", p)
    return p


CURVE = short(example("proto_iodine_curve.json"), "iodine-curve-short", ("p0", "p2", "p4", "p5"))
CHECK = short(example("proto_iodine_check.json"), "iodine-check-short", ("p0",))


@pytest.fixture
def core():
    utime.use_real()
    c = FakeCore()
    c.codes = {"GOOD1234": "ok"}
    c.protocols = [CURVE, CHECK]
    c.poll_s = 1
    yield c
    c.close()


def completed(core, run):
    return any(e["run"] == run and e["type"] == "state" and e["body"]["to"] == "completed" for e in list(core.events.values()))


def run_now(core, cid, proto):
    core.commands = [{"id": cid, "action": "run_now", "protocol": proto["protocol"], "version": proto["version"]}]
    assert wait(lambda: str(cid) in core.acks, 30), "run_now was not acked"
    run = core.acks[str(cid)]["run"]
    assert wait(lambda: completed(core, run), 300), [(e["body"].get("to"), e["body"].get("reason")) for e in core.all_events()
                                                    if e["type"] == "state" and e["run"] == run]
    evs = [e for e in core.all_events() if e["run"] == run]
    for i in range(0, len(evs), 500):
        assert not validate.errors("event", {"edge": "tower-223344556677", "events": evs[i:i + 500]})
    return evs


def calc(command, data):
    p = subprocess.run([CALC, command], input=json.dumps(data), capture_output=True, text=True, timeout=60)
    out = json.loads(p.stdout)
    assert p.returncode == 0, out
    return out


def test_iodine_curve_and_weekly_check_from_claim_to_upload(core, tmp_path):
    tw = Tower(tmp_path, core.url, "--setup")
    try:
        port = int(tw.expect(["PORTAL"])[1])
        tw.expect(["MODE", "setup"])
        urllib.request.urlopen("http://127.0.0.1:%d/setup" % port, timeout=15, data=urllib.parse.urlencode(
            {"ssid": "home", "password": "pw", "code": "GOOD1234"}).encode())
        tw.expect(["MODE", "normal"])

        curve = run_now(core, 1, CURVE)
        std = [e for e in curve if e["type"] == "dose" and e["body"]["channel"] == 30]
        assert [(e["body"]["step"], e["body"]["source"], e["cell"]) for e in std] == [
            ("p2_standard", "standard", "c"), ("p4_standard", "standard", "c"), ("p5_standard", "standard", "c")]
        assert all(abs(e["body"]["mass_g"] - e["body"]["requested_mass_g"]) <= 0.005 + 1e-9 for e in std), std
        assert {e["cell"] for e in curve if e["type"] == "dose"} == {"c"}

        check = run_now(core, 2, CHECK)
        assert [e["body"]["step"] for e in check if e["type"] == "dose" and e["body"]["channel"] == 30] == ["p0_standard"]

        if os.path.exists(CALC):
            base = {"parameter": "iodine", "unit": "ppm", "channel": "f6", "standard": {"conc": 0.60, "lot": "P1-E2E"}}
            out = calc("color-curve", dict(base, events=curve))
            assert out["acceptance"]["accepted"], out["acceptance"]
            assert [p["point"] for p in out["points"]] == ["p0", "p2", "p4", "p5"] and out["points"][3]["repeat_of"] == "p2"
            chk = calc("color-check", dict(base, events=check, curve=out["curve"]))
            assert chk["passed"] and abs(chk["recovery"] - 1) < 0.05, chk
    finally:
        tw.kill()
