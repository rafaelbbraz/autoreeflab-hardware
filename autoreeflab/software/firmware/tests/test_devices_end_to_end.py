"""NEXT.md step 7, process level: pc.py (another process, fake HAL, real clock) as probes, fluorometer and power box
against the fake Core over real HTTP: setup portal → claim (kind) → normal mode → events uploaded, all contract-valid,
with the device's own edge. Like test_end_to_end.py for the tower."""
import copy
import json
import os
import urllib.parse
import urllib.request

import pytest
import utime

import validate
from fake_core import FakeCore
from tower_process import Device, wait

CONTRACT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "contract")


@pytest.fixture
def core():
    utime.use_real()
    c = FakeCore()
    c.codes = {"GOOD1234": "ok"}
    c.poll_s = 1
    yield c
    c.close()


def pair(dev, core, kind):
    """portal by HTTP → claim; → device_id"""
    device_id = dev.expect(["DEVICE"])[1]
    assert device_id == kind + "-223344556677"
    port = int(dev.expect(["PORTAL"])[1])
    dev.expect(["MODE", "setup"])
    base = "http://127.0.0.1:%d" % port
    assert 'name="code"' in urllib.request.urlopen(base + "/", timeout=5).read().decode()
    r = urllib.request.urlopen(base + "/setup", timeout=15, data=urllib.parse.urlencode(
        {"ssid": "home", "password": "pw", "code": "GOOD1234"}).encode())
    assert r.status == 200 and core.tokens
    claim = core.claims[-1]
    assert claim["kind"] == kind and claim["device_id"] == device_id and not validate.errors("claim", claim)
    dev.expect(["MODE", "normal"])
    return device_id


def valid(core, device_id):
    evs = core.all_events()
    assert evs and all(e["edge"] == device_id for e in evs)
    assert not validate.errors("event", {"edge": device_id, "events": evs[:500]})
    return evs


def test_probes_pair_and_upload_periodic_readings(core, tmp_path):
    core.read_every_s = 10                                  # the floor (MIN_READ_EVERY_S)
    dev = Device(tmp_path, core.url, "--setup", "--instrument", "probes")
    try:
        device_id = pair(dev, core, "probes")
        assert wait(lambda: len([e for e in list(core.events.values()) if e["type"] == "reading"]) >= 2, 30)
        evs = valid(core, device_id)
        rd = [e for e in evs if e["type"] == "reading"]
        assert all(e["device"] == "probes" and e["body"]["source"] == "periodic" and e["run"] is None for e in rd)
        assert set(rd[0]["body"]["data"]) == {"ph_mV", "orp_mV", "temperature_C"}
    finally:
        dev.kill()


def test_fluorometer_pairs_and_runs_ammonia_by_opa(core, tmp_path):
    with open(os.path.join(CONTRACT, "examples", "valid", "proto_nh3_opa.json")) as f:
        proto = json.load(f)
    proto = copy.deepcopy(proto)
    for s in proto["steps"]:
        if s["type"] == "wait":
            s["s"] = 1                                      # the 2 h reaction, shortened for the test
    core.protocols = [proto]
    dev = Device(tmp_path, core.url, "--setup", "--instrument", "fluorometer")
    try:
        device_id = pair(dev, core, "fluorometer")
        core.commands = [{"id": 1, "action": "run_now", "protocol": "nh3-opa", "version": 1}]
        assert wait(lambda: "1" in core.acks, 20), "run_now was not acked"
        run = core.acks["1"]["run"]
        assert wait(lambda: any(e["run"] == run and e["type"] == "state" and e["body"]["to"] in ("completed", "aborted")
                                for e in list(core.events.values())), 120)
        evs = valid(core, device_id)
        assert [e["body"]["to"] for e in evs if e["type"] == "state"][-1] == "completed"
        signal = [e for e in evs if e["type"] == "reading" and e["body"].get("step", "").startswith("signal")]
        assert len(signal) == 3 and all(e["body"]["data"]["opa_signal_V"] > 0 for e in signal)
        assert {e["body"]["source"] for e in evs if e["type"] == "dose"} == {"sample", "OPA"}
    finally:
        dev.kill()


def test_power_box_pairs_and_sends_alerts_and_battery(core, tmp_path):
    signals = tmp_path / "signals.json"
    signals.write_text("[]")
    core.read_every_s = 10
    dev = Device(tmp_path / "flash", core.url, "--setup", "--instrument", "power-box", "--signals", str(signals))
    try:
        device_id = pair(dev, core, "power-box")
        assert wait(lambda: any(e["type"] == "reading" for e in list(core.events.values())), 20), "no battery reading"
        signals.write_text('["mains_failure"]')
        assert wait(lambda: any(e["type"] == "alert" and e["body"].get("event") == "mains_failure"
                                for e in list(core.events.values())), 10), "the alert did not arrive"
        signals.write_text("[]")
        assert wait(lambda: any(e["type"] == "alert" and e["body"].get("event") == "mains_failure"
                                and e["body"]["active"] is False for e in list(core.events.values())), 10)
        evs = valid(core, device_id)
        al = [(e["body"]["event"], e["body"]["active"], e["body"]["seq"]) for e in evs
              if e["type"] == "alert" and e["body"]["event"] != "restart"]
        assert al == [("mains_failure", True, 1), ("mains_failure", False, 2)]
        bat = [e for e in evs if e["type"] == "reading"]
        assert bat[0]["device"] == "power-box" and bat[0]["body"]["source"] == "battery" and bat[0]["body"]["data"]["vbat_V"] > 20
    finally:
        dev.kill()
