"""End to end for steps 5 and 6: pc.py (the whole standalone tower in another process, fake HAL with the color
chemistry) claimed by a fake Core over real HTTP runs a phosphate color protocol (cell c) and then a calcium titration
with a color endpoint (cell t), both derived from the contract's examples; every uploaded event is valid against the
contract; with the Rust calc built, the Ca run goes through `arl-calc ca` and gives the fake sump's 420 ppm."""
import copy
import json
import math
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


def short(p, name, waits):
    """the example protocol without the slow rinses, with short waits and 1 s stirs (real clock; --fast speeds the
    reactions)"""
    p = copy.deepcopy(p)
    p["protocol"], p["steps"] = name, [s for s in p["steps"] if s["type"] != "rinse"]
    for s in p["steps"]:
        if s["type"] == "wait":
            s["s"] = waits
        if s["type"] == "stir" and "s" in s:
            s["s"] = 1
        for sub in s.get("substeps", []):
            if sub["type"] == "wait":
                sub["s"] = 0.2
    return p


PO4 = short(example("proto_po4_color.json"), "po4-short", 3)
CA = short(example("proto_ca_titration.json"), "ca-short", 1)


@pytest.fixture
def core():
    utime.use_real()
    c = FakeCore()
    c.codes = {"GOOD1234": "ok"}
    c.protocols = [PO4, CA]
    c.poll_s = 1
    yield c
    c.close()


def completed(core, run):
    return any(e["run"] == run and e["type"] == "state" and e["body"]["to"] == "completed" for e in list(core.events.values()))


def run_now(core, cid, proto):
    core.commands = [{"id": cid, "action": "run_now", "protocol": proto["protocol"], "version": proto["version"]}]
    assert wait(lambda: str(cid) in core.acks, 30), "run_now was not acked"
    run = core.acks[str(cid)]["run"]
    assert wait(lambda: completed(core, run), 240), [(e["body"].get("to"), e["body"].get("reason")) for e in core.all_events()
                                                    if e["type"] == "state" and e["run"] == run]
    evs = [e for e in core.all_events() if e["run"] == run]
    for i in range(0, len(evs), 500):
        assert not validate.errors("event", {"edge": "tower-223344556677", "events": evs[i:i + 500]})
    return evs


def data(evs, step):
    return [e["body"]["data"] for e in evs if e["type"] == "reading" and (e["body"].get("step") or "").split(".")[0] == step
            and "as7341_f8" in e["body"].get("data", {})]


def test_phosphate_color_and_calcium_titration_from_claim_to_upload(core, tmp_path):
    tw = Tower(tmp_path, core.url, "--setup")
    try:
        port = int(tw.expect(["PORTAL"])[1])
        tw.expect(["MODE", "setup"])
        urllib.request.urlopen("http://127.0.0.1:%d/setup" % port, timeout=15, data=urllib.parse.urlencode(
            {"ssid": "home", "password": "pw", "code": "GOOD1234"}).encode())
        tw.expect(["MODE", "normal"])

        po4 = run_now(core, 1, PO4)
        blank = [d["as7341_f8"] for d in data(po4, "blank")]
        color = [d["as7341_f8"] for d in data(po4, "color")]
        assert len(blank) == len(color) == 3
        a = -math.log10(sum(color) / sum(blank))
        assert 0.02 < a < 0.04, a                       # 0.06 ppm: ~0.017 of product + 0.010 of reagent blank at 680 nm
        assert {e["cell"] for e in po4 if e["type"] == "dose"} == {"c"}

        ca = run_now(core, 2, CA)
        r = [d["as7341_f5"] / d["as7341_f7"] for d in data(ca, "titrate")]
        assert r[0] < 0.4 and r[-1] > 1.0, (r[0], r[-1])  # wine red → blue
        assert {e["cell"] for e in ca if e["type"] == "dose"} == {"t"}
        if os.path.exists(CALC):
            p = subprocess.run([CALC, "ca"], input=json.dumps({"titrant": {"c_mol_kg": 0.05}, "events": ca, "n_mc": 200}),
                               capture_output=True, text=True, timeout=60)
            out = json.loads(p.stdout)
            assert p.returncode == 0 and abs(out["value"] - 420.0) <= 2 * out["u"] + 2.0, out
    finally:
        tw.kill()
