"""End to end on the PC: pc.py (the whole standalone tower in another process, fake HAL with seawater chemistry)
talks to a fake Core over real HTTP — setup portal → claim → normal mode → "measure now" → run → events uploaded and
valid → restart keeps the settings → token revoked → back to setup mode. Real clock: the run takes ~15 s (13 titrant
doses of ~1 s each; ~18 s for the whole test); the 120 s budget leaves ~8× for a slow host (the fake pumps follow the wall clock, so a loaded
machine stretches every dose)."""
import urllib.parse
import urllib.request

import pytest
import utime

import validate
from fake_core import FakeCore
from tower_process import Tower, wait

SHORT_KH = {
    "protocol": "kh-short", "version": 1, "contract": "2.1", "requires": {"tower": ">=2.0"},
    "reagents": ["KH TIT"], "calibrations": [],
    "steps": [
        {"id": "sample", "type": "dose", "on": "tower", "cell": "t", "channel": 1, "source": "sample", "mass_g": 2.0,
         "tolerance_g": 0.1},
        {"id": "stir", "type": "stir", "on": "tower", "cell": "t", "rpm": 400},
        {"id": "titrate", "type": "repeat", "until": "end_of_curve", "delta_mV": 150, "max_steps": 30, "substeps": [
            # 20 mg tolerance: 2 fine pulses per dose instead of ~14 (this test is the pairing/upload journey, not the
            # titration accuracy: test_executor.py and test_seawater.py cover that with the default 5 mg)
            {"type": "dose", "on": "tower", "cell": "t", "channel": 6, "source": "KH TIT", "mass_g": 0.1,
             "tolerance_g": 0.02},
            {"type": "read", "on": "tower", "cell": "t", "channels": ["ph", "temperature", "mass"]}]},
        {"id": "discard", "type": "drain", "on": "tower", "cell": "t", "leave_mL": 0, "resumable": True}],
    "limits": {"max_duration_min": 10}, "failures": {"retry_step": 0, "then": "abort_with_rinse"},
}


@pytest.fixture
def core():
    utime.use_real()
    c = FakeCore()
    c.codes = {"GOOD1234": "ok"}
    c.protocols = [SHORT_KH]
    c.poll_s = 1
    yield c
    c.close()


def test_portal_claim_measure_now_upload_restart_and_revoke(core, tmp_path):
    tw = Tower(tmp_path, core.url, "--setup")
    try:
        assert tw.expect(["DEVICE"])[1] == "tower-223344556677"
        port = int(tw.expect(["PORTAL"])[1])
        tw.expect(["MODE", "setup"])
        base = "http://127.0.0.1:%d" % port
        assert 'name="code"' in urllib.request.urlopen(base + "/", timeout=5).read().decode()
        r = urllib.request.urlopen(base + "/setup", timeout=15, data=urllib.parse.urlencode(
            {"ssid": "home", "password": "pw", "code": "GOOD1234"}).encode())
        assert r.status == 200 and core.tokens
        tw.expect(["MODE", "normal"])
        core.commands = [{"id": 1, "action": "run_now", "protocol": "kh-short", "version": 1}]
        assert wait(lambda: "1" in core.acks), "run_now was not acked"
        run = core.acks["1"]["run"]
        assert wait(lambda: any(e["run"] == run and e["type"] == "state" and e["body"]["to"] == "completed"
                                for e in list(core.events.values())), 120), \
            ("the run did not arrive completed", [(e["body"].get("to"), e["body"].get("reason"), e["body"].get("step"))
                                                  for e in core.all_events() if e["type"] == "state"])
        evs = core.all_events()
        assert not validate.errors("event", {"edge": "tower-223344556677", "events": evs[:500]})
        mv = [e["body"]["data"]["ph_mV"] for e in evs if e["type"] == "reading" and e["body"].get("step") == "titrate.1"]
        assert mv[-1] - mv[0] >= 150 and mv[0] < 200      # 0.1 g of 0.05 mol/kg acid already in a 2 g sample
        assert core.firmware_seen
    finally:
        tw.kill()
    # restart: settings survive, straight to normal mode
    tw = Tower(tmp_path, core.url)
    try:
        tw.expect(["MODE", "normal"])
        hits = core.config_hits
        assert wait(lambda: core.config_hits > hits, 10)
        core.revoke()                                       # "Remove tower" in the app
        tw.expect(["PORTAL"], 15)
        tw.expect(["MODE", "setup"])
    finally:
        tw.kill()
