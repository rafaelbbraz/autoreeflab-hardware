"""NEXT.md step 7 (firmware side): the other instruments are standalone like the tower — same settings, portal,
claim, journal, timebase and HTTP client — each with its own work:
  probes      periodic readings (pH mV, ORP, temperature) every `read_every_s` of the Core config → `reading` events;
  fluorometer runs its protocols through the executor (nh3-opa, chl-in-vivo from the contract examples);
  power box   the Alerter on the signal pins + the DRS battery → `alert` / `reading` events through /api/device/events.
Fake clock; every uploaded batch passes contract/validate.py (the fake Core checks it)."""
import copy
import json
import os

import arl
import network
import pytest
import utime

import validate
from arl import startup
from arl.hal_fake import HalFake
from arl.standalone import Standalone
from fake_core import FakeCore

CONTRACT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "contract")
UID = bytes.fromhex("0011223344556677")


def example(name):
    with open(os.path.join(CONTRACT, "examples", "valid", name + ".json")) as f:
        return json.load(f)


@pytest.fixture
def core():
    c = FakeCore()
    yield c
    c.close()


@pytest.fixture
def make(tmp_path, core):
    network.simulate({"home": "secret"})
    made = []

    def _m(kind, configured=True, **cfg_over):
        cfg = startup.config(kind)
        os.makedirs(str(tmp_path / kind), exist_ok=True)
        for k, v in cfg_over.items():
            setattr(cfg, k, v)
        app = Standalone(cfg, HalFake(cfg), root=str(tmp_path / kind), portal_port=0, default_core_url=core.url,
                         reboot=lambda: None, unique_id=UID)
        if configured:
            core.codes["CODE%04d" % len(core.claims)] = "ok"
            st, body = core.claim({"code": "CODE%04d" % len(core.claims), "device_id": app.settings.device_id,
                                   "kind": kind, "model": cfg.MODEL, "firmware": arl.FIRMWARE})
            assert st == 201, body
            app.settings.update(wifi_ssid="home", wifi_password="secret", core_url=core.url, token=body["token"])
            app.enter_normal()
        made.append(app)
        return app
    yield _m
    for a in made:
        a.close()
    network.simulate(None)


def run(app, ms):
    """loop turns until `ms` of fake time went by (an idle turn waits ~100 ms on the fake clock)"""
    t0 = utime.ticks_ms()
    while utime.ticks_diff(utime.ticks_ms(), t0) < ms:
        app.step()


def events(core, type_=None):
    return [e for e in core.all_events() if type_ is None or e["type"] == type_]


# ================================================================================================ identity + claim
@pytest.mark.parametrize("kind, model", [("probes", "probes-sump-v1"), ("fluorometer", "fluorometer-v1"),
                                         ("power-box", "power-box-v1")])
def test_each_kind_has_its_device_id_and_claims_through_the_portal(make, core, kind, model):
    app = make(kind, configured=False)
    assert app.settings.device_id == kind + "-223344556677" and app.mode == "setup"
    core.codes["GOOD1234"] = "ok"
    app.portal.handle("POST", "/setup", b"ssid=home&password=secret&code=GOOD1234")
    assert core.claims[-1] == {"code": "GOOD1234", "device_id": kind + "-223344556677", "kind": kind, "model": model,
                               "firmware": arl.FIRMWARE}
    assert not validate.errors("claim", core.claims[-1])
    run(app, 4000)
    assert app.mode == "normal"
    run(app, 1000)
    restart = [e for e in events(core, "alert") if e["body"]["event"] == "restart"]
    assert restart and restart[0]["device"] == kind and restart[0]["edge"] == kind + "-223344556677"


# ================================================================================================ probes
def test_probes_read_periodically_and_upload_contract_readings(make, core):
    core.poll_s = 30
    app = make("probes")
    run(app, 1000)
    first = [e for e in events(core, "reading") if e["body"].get("source") == "periodic"]
    assert len(first) == 1                                   # the first reading right away
    run(app, app.cfg.READ_EVERY_S * 1000)
    rd = [e for e in events(core, "reading") if e["body"].get("source") == "periodic"]
    assert len(rd) == 2 and all(e["device"] == "probes" and e["run"] is None for e in rd)
    assert set(rd[0]["body"]["data"]) == {"ph_mV", "orp_mV", "temperature_C"}
    assert abs(rd[0]["body"]["data"]["ph_mV"] - (400 - 59.16 * 8.15)) < 2 and rd[0]["body"]["data"]["orp_mV"] == 352.0
    assert not validate.errors("event", {"edge": app.settings.device_id, "events": events(core)})


def test_probes_interval_comes_from_the_core_config(make, core):
    core.poll_s = 30
    core.read_every_s = 10
    app = make("probes")
    run(app, 60500)
    assert app.config["read_every_s"] == 10
    assert len([e for e in events(core, "reading") if e["body"].get("source") == "periodic"]) == 7   # 0, 10 … 60 s


def test_probes_interval_has_a_floor(make, core):
    core.read_every_s = 1
    app = make("probes")
    run(app, 30500)
    assert len(events(core, "reading")) == 4                 # every 10 s at most (MIN_READ_EVERY_S)


def test_a_probe_that_fails_becomes_an_error_event(make, core):
    app = make("probes")
    app.hal.sensor_failure = "orp"
    run(app, 1000)
    err = events(core, "error")
    assert err and err[0]["body"]["reason"] == "periodic reading failed" and err[0]["body"]["response"]["code"] == "sensor"
    assert not [e for e in events(core, "reading") if e["body"].get("source") == "periodic"]


def test_probes_keep_reading_offline_and_upload_when_back(make, core):
    core.poll_s = 30
    app = make("probes")
    run(app, 1000)
    core.down()
    run(app, 3 * app.cfg.READ_EVERY_S * 1000)
    assert app.journal.pending() >= 3
    core.up()
    run(app, 61000)
    assert len([e for e in events(core, "reading") if e["body"].get("source") == "periodic"]) >= 4
    assert app.journal.pending() == 0


# ================================================================================================ fluorometer
def short(proto, wait_s=1):
    p = copy.deepcopy(proto)
    for s in p["steps"]:
        if s["type"] == "wait":
            s["s"] = wait_s
    return p


@pytest.mark.parametrize("name", ["proto_nh3_opa", "proto_chl_in_vivo"])
def test_fluorometer_runs_its_contract_protocols(make, core, name):
    proto = short(example(name))
    core.protocols = [proto]
    app = make("fluorometer", UL_S={k: 1000.0 for k in range(1, 6)}, DRAIN_S=1)
    core.commands = [{"id": 7, "action": "run_now", "protocol": proto["protocol"], "version": 1}]
    for _ in range(4000):
        app.step()
        if any(e["type"] == "state" and e["body"]["to"] in ("completed", "aborted") for e in core.all_events()):
            break
    states = [e["body"]["to"] for e in events(core, "state")]
    assert states[-1] == "completed", [(e["body"]["to"], e["body"].get("reason")) for e in events(core, "state")]
    assert core.acks["7"]["ok"] is True
    channel = "opa" if "nh3" in name else "chl"
    rd = [e for e in events(core, "reading") if e["body"].get("step", "").startswith("signal")]
    assert len(rd) == 3 and all(e["device"] == "fluorometer" and e["body"]["data"][channel + "_signal_V"] > 0 for e in rd)
    doses = events(core, "dose")
    assert doses and all("volume_uL" in e["body"] for e in doses)
    assert not validate.errors("event", {"edge": "fluorometer-223344556677", "events": events(core)})


def test_fluorometer_abort_with_rinse_drains_and_rinses_the_cuvette(make, core):
    proto = short(example("proto_nh3_opa"))
    core.protocols = [proto]
    app = make("fluorometer", UL_S={k: 1000.0 for k in range(1, 6)}, DRAIN_S=1)
    app.hal.sensor_failure = "ads1220"
    core.commands = [{"id": 8, "action": "run_now", "protocol": "nh3-opa", "version": 1}]
    for _ in range(4000):
        app.step()
        if any(e["type"] == "state" and e["body"]["to"] == "aborted" for e in core.all_events()):
            break
    cmds = [e["body"]["action"] for e in events(core, "command") if e["body"].get("step", "").startswith("cleanup")]
    assert cmds == ["drain", "rinse"]


# ================================================================================================ power box
def alert_events(core):
    return [(e["body"]["event"], e["body"]["active"], e["body"]["seq"]) for e in events(core, "alert")
            if e["body"]["event"] != "restart"]


def test_power_box_alerts_go_to_the_core_as_contract_events(make, core):
    app = make("power-box")
    app.hal.drs = None
    run(app, 2000)
    assert alert_events(core) == []
    app.hal.alarms.add("mains_failure")
    run(app, 500)
    assert alert_events(core) == [("mains_failure", True, 1)]
    app.hal.alarms.discard("mains_failure")
    app.hal.alarms.add("leak")
    run(app, 500)
    assert alert_events(core) == [("mains_failure", True, 1), ("leak", True, 2), ("mains_failure", False, 3)] or \
        alert_events(core) == [("mains_failure", True, 1), ("mains_failure", False, 2), ("leak", True, 3)]
    ev = events(core, "alert")
    assert all(e["device"] == "power-box" and e["edge"] == "power-box-223344556677" for e in ev)
    assert not validate.errors("event", {"edge": "power-box-223344556677", "events": events(core)})


def test_power_box_bounce_is_not_an_alert(make, core):
    app = make("power-box")
    for _ in range(10):
        app.hal.alarms.add("leak")
        run(app, 100)
        app.hal.alarms.discard("leak")
        run(app, 100)
    assert alert_events(core) == []


def test_power_box_battery_reading_every_read_every_s(make, core):
    core.poll_s = 30
    app = make("power-box")
    run(app, 1000)
    run(app, 120000)
    bat = events(core, "reading")
    assert len(bat) == 3 and all(e["body"]["source"] == "battery" and e["device"] == "power-box" for e in bat)
    assert bat[0]["body"]["data"]["vbat_V"] > 20 and bat[0]["body"]["faults"] == []
    core.read_every_s = 10                                   # picked up on the next poll (poll_s 30)
    run(app, 61000)
    assert len(events(core, "reading")) >= 6
    assert not validate.errors("event", {"edge": "power-box-223344556677", "events": events(core)})


def test_power_box_silent_drs_does_not_disturb_the_alerts(make, core):
    app = make("power-box")
    app.hal.sensor_failure = "drs"
    app.hal.alarms.add("relay_cut")
    run(app, 1000)
    assert alert_events(core) == [("relay_cut", True, 1)] and events(core, "reading") == []


def test_power_box_new_alert_goes_out_at_once_even_after_the_core_was_down(make, core):
    app = make("power-box")
    app.hal.drs = None
    run(app, 1000)
    core.down()
    app.hal.alarms.add("battery_low")
    run(app, 1000)                                            # fails: backoff 5 s, the alert waits in the journal
    assert alert_events(core) == []
    core.up()
    app.hal.alarms.add("supply_stopped")                      # a new alert does not wait for the backoff
    run(app, 600)
    assert [a[0] for a in alert_events(core)] == ["battery_low", "supply_stopped"]


def test_power_box_feeds_the_watchdog_and_reads_every_loop_turn(make, core):
    app = make("power-box")
    core.down()
    run(app, 30000)
    assert app.hal.wdt is not None and app.hal.wdt.longest_gap < app.cfg.WDT_MS


def test_power_box_has_no_actions_but_state_and_stop(make):
    app = make("power-box")
    assert app.cfg.ACTIONS == ("stop", "state") and app.core.capabilities()["actions"] == ["stop", "state"]
