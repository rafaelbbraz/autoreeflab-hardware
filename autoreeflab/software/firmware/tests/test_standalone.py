"""Step 10: the standalone loop — setup mode → normal mode, config polling with X-Firmware, "measure now", schedules
(only with a valid time), command acks, journal upload, 401 → setup mode, offline keeps running, factory reset."""
import copy
from datetime import datetime, timezone

import arl

import network
import ntptime
import pytest
import utime

import validate
from arl import startup
from arl.hal_fake import HalFake
from arl.standalone import Standalone
from arl.timebase import iso, parse_iso
from fake_core import FakeCore

SHORT = {
    "protocol": "short", "version": 2, "contract": "2.1", "requires": {"tower": ">=2.0"},
    "reagents": [], "calibrations": [],
    "steps": [
        {"id": "sample", "type": "dose", "on": "tower", "cell": "t", "channel": 1, "source": "sample", "mass_g": 2.0},
        {"id": "read", "type": "read", "on": "tower", "cell": "t", "channels": ["ph", "mass"]},
        {"id": "discard", "type": "drain", "on": "tower", "cell": "t", "resumable": True}],
}


@pytest.fixture
def core():
    c = FakeCore()
    c.codes = {"GOOD1234": "ok"}
    c.protocols = [SHORT]
    yield c
    c.close()


class Button:
    pressed = False

    def __call__(self):
        return 0 if self.pressed else 1


@pytest.fixture
def make(tmp_path, core):
    network.simulate({"home": "secret"})
    made = []

    def _m(configured=True):
        cfg = startup.config("tower")
        cfg.RINSE_STIR_S, cfg.DRAIN_STALL_S, cfg.SETTLE_MS = 1, 2, 150
        btn = Button()
        app = Standalone(cfg, HalFake(cfg), root=str(tmp_path), portal_port=0, default_core_url=core.url,
                         button_read=btn, reboot=lambda: None)
        app.button_state = btn
        if configured:
            app.settings.update(wifi_ssid="home", wifi_password="secret", core_url=core.url,
                                token=claim(core, app))
            app.enter_normal()
        made.append(app)
        return app
    yield _m
    for a in made:
        a.close()
    network.simulate(None)


def claim(core, app):
    core.codes["X%07d" % len(core.claims)] = "ok"
    code = "X%07d" % len(core.claims)
    st, body = core.claim({"code": code, "device_id": app.settings.device_id, "kind": app.cfg.DEV, "model": "m",
                           "firmware": arl.FIRMWARE})
    return body["token"]


def turns(app, n=50, until=None):
    for _ in range(n):
        app.step()
        if until and until():
            return True
    return False


def test_new_tower_starts_in_setup_mode_and_goes_normal_after_the_portal(make, core):
    app = make(configured=False)
    assert app.mode == "setup" and app.ap.active() and app.ap.config("essid") == "AutoReefLab-6677"
    st, _, body = app.portal.handle("POST", "/setup", b"ssid=home&password=secret&code=GOOD1234")
    assert app.portal.done
    turns(app, 5)
    utime.advance(5000)
    assert turns(app, 20, until=lambda: app.mode == "normal")
    assert not app.ap.active()
    turns(app, 3)
    assert core.config_hits >= 1 and core.firmware_seen == arl.FIRMWARE
    restart = [e for e in core.all_events() if e["type"] == "alert" and e["body"]["event"] == "restart"]
    assert restart and restart[0]["device"] == "tower"


def test_setup_led_pattern_while_in_the_portal(make):
    app = make(configured=False)
    seen = set()
    for _ in range(60):
        app.step()
        utime.advance(50)
        seen.add(app.hal.status_led_on)
    assert seen == {True, False}


def test_run_now_is_acked_run_and_uploaded(make, core):
    core.commands = [{"id": 7, "action": "run_now", "protocol": "short", "version": 2}]
    app = make()
    assert turns(app, 400, until=lambda: "7" in core.acks and not app.ex.active() and app.journal.pending() == 0)
    ack = core.acks["7"]
    assert ack["ok"] is True
    evs = core.all_events()
    run = [e for e in evs if e.get("run") == ack["run"]]
    assert run and run[-1]["type"] == "state" and run[-1]["body"]["to"] == "completed"
    assert all(e["edge"] == app.settings.device_id for e in evs)


def test_run_now_waits_while_another_run_is_active(make, core):
    app = make()
    app.ex.start(SHORT)
    core.commands = [{"id": 8, "action": "run_now", "protocol": "short"}]
    app.poll()
    assert "8" not in core.acks                          # still pending at the Core
    assert turns(app, 400, until=lambda: "8" in core.acks)
    assert core.acks["8"]["ok"] is True


def test_unknown_protocol_is_acked_false(make, core):
    core.commands = [{"id": 9, "action": "run_now", "protocol": "nope", "version": 1}]
    app = make()
    app.poll()
    assert core.acks["9"]["ok"] is False and "nope" in core.acks["9"]["error"] and not app.ex.active()


def test_a_command_whose_ack_failed_is_not_run_twice(make, core):
    core.commands = [{"id": 10, "action": "run_now", "protocol": "short", "version": 2}]
    core.fail_acks = True
    app = make()
    app.poll()
    rid = app.ex.run_id()
    assert rid and "10" not in core.acks
    core.fail_acks = False
    app.poll()
    assert core.acks["10"] == {"ok": True, "run": rid} and app.ex.run_id() == rid


def test_schedule_runs_when_due_and_once_per_slot(make, core):
    core.schedules = [{"id": 3, "protocol": "short", "version": 2, "every_h": 6,
                       "next_at": iso(parse_iso("2026-12-20T09:00:00Z"))}]
    core.server_time = "2026-12-20T10:00:00.000Z"
    ntptime.fail = True
    try:
        app = make()
        app.poll()
        assert app.ts.valid and app.ts.source == "core"
        turns(app, 2)
        first = app.ex.run_id()
        assert first is not None
        app.ex.run()
        core.server_time = None                           # the Core clock moves on like ours
        turns(app, 5)
        assert app.ex.run_id() == first                  # the same slot does not run again
        utime.advance(6 * 3600 * 1000)                    # next slot (15:00)
        turns(app, 3)
        assert app.ex.run_id() != first
    finally:
        ntptime.fail = False


def test_no_valid_time_no_scheduled_run(make, core, tmp_path):
    app = make()
    app.settings.save_config({"poll_s": 60, "protocols": [SHORT], "schedules": [
        {"id": 3, "protocol": "short", "version": 2, "every_h": 1, "next_at": "2026-12-20T09:00:00.000Z"}]})
    app.settings.update(core_url="http://127.0.0.1:1")   # offline: no server_time
    ntptime.fail = True
    try:
        app.enter_normal()
        turns(app, 10)
        assert not app.ts.valid and app.ex.run_id() is None
    finally:
        ntptime.fail = False


def test_offline_keeps_running_schedules_and_the_journal(make, core):
    app = make()
    app.ts.sync()
    good = core.url
    app.settings.save_config({"poll_s": 60, "protocols": [SHORT], "schedules": [
        {"id": 4, "protocol": "short", "version": 2, "every_h": 1, "next_at": iso(app.ts.now_ms() - 1000)}]})
    app.settings.update(core_url="http://127.0.0.1:1")
    app.enter_normal()
    assert turns(app, 400, until=lambda: app.ex.state == "completed")
    assert app.journal.pending() > 0 and not core.all_events()
    app.settings.update(core_url=good)
    app.enter_normal()
    assert turns(app, 50, until=lambda: app.journal.pending() == 0)
    evs = core.all_events()
    assert any(e["type"] == "state" and e["body"]["to"] == "completed" for e in evs)


def test_401_clears_the_token_and_goes_to_setup(make, core):
    app = make()
    core.revoke()
    app.poll()
    assert app.mode == "setup" and app.settings.get("token") is None and app.ap.active()


def test_factory_reset_command(make, core):
    core.commands = [{"id": 11, "action": "factory_reset"}]
    app = make()
    app.poll()
    assert core.acks["11"] == {"ok": True}
    assert app.mode == "setup" and not app.settings.configured() and app.settings.get("wifi_ssid") is None


def test_reset_button_held_10_s(make):
    app = make()
    app.button_state.pressed = True
    app.step()
    utime.advance(10001)
    app.step()
    assert app.mode == "setup" and not app.settings.configured()


# ================================================================== step 13: failure journeys with the fake clock
class Spy:
    """wraps the HTTP request: records the (fake) time of every call; `down` = the Core does not answer"""

    def __init__(self, app):
        from arl import http_client
        self.real, self.down, self.calls = http_client.request, False, []
        app.request = self

    def __call__(self, method, url, **kw):
        self.calls.append((utime.ticks_ms(), method, url.split("/api/")[-1]))
        if self.down:
            raise OSError(111, "connection refused (fake)")
        return self.real(method, url, **kw)


def test_core_down_backs_off_5_to_60_s_and_reconnects(make, core):
    app = make()
    spy = Spy(app)
    spy.down = True
    turns(app, 3000, until=lambda: len(spy.calls) >= 7)
    t = [c[0] for c in spy.calls]
    gaps = [utime.ticks_diff(b, a) for a, b in zip(t, t[1:])]
    for gap, want in zip(gaps, [5000, 10000, 20000, 40000, 60000, 60000]):
        assert want <= gap <= want + 300, gaps
    hits = core.config_hits
    spy.down = False
    assert turns(app, 700, until=lambda: core.config_hits > hits)
    assert app.backoff_ms == 0 and app.mode == "normal"


def test_wifi_drop_keeps_the_run_going_and_reconnects(make, core):
    app = make()
    spy = Spy(app)
    turns(app, 3)
    app.sta.drop = True                                   # the router goes down
    app.ex.start(SHORT)
    n = len(spy.calls)
    assert turns(app, 600, until=lambda: app.ex.state == "completed")
    assert len(spy.calls) == n and app.journal.pending() > 0      # no network call while the Wi-Fi is down
    app.sta.drop = False
    assert turns(app, 400, until=lambda: app.journal.pending() == 0)
    assert any(e["type"] == "state" and e["body"]["to"] == "completed" for e in core.all_events())


def test_measure_now_waits_for_the_core_time_when_ntp_fails(make, core):
    ntptime.fail = True
    core.send_server_time = False
    core.commands = [{"id": 12, "action": "run_now", "protocol": "short", "version": 2}]
    try:
        app = make()
        turns(app, 30)
        assert not app.ts.valid and "12" not in core.acks and not app.ex.active()   # pending at the Core
        core.send_server_time = True
        utime.advance(60000)
        assert turns(app, 20, until=lambda: "12" in core.acks)
        assert core.acks["12"]["ok"] is True and app.ts.source == "core"
        assert turns(app, 400, until=lambda: not app.ex.active() and app.journal.pending() == 0)
        run = [e for e in core.all_events() if e.get("run") == core.acks["12"]["run"]]
        assert run and all(e["t"] and e["t"][:4] == str(datetime.now(timezone.utc).year) for e in run)
    finally:
        ntptime.fail = False


def runs_started(core, app):
    evs = core.all_events() + list(app.journal.events())
    return {e["run"] for e in evs if e["type"] == "state" and e["body"]["to"] == "scheduled"}


def test_lost_ack_survives_a_power_cut_and_the_command_runs_once(make, core):
    core.commands = [{"id": 13, "action": "run_now", "protocol": "short", "version": 2}]
    core.fail_acks = True
    app = make()
    app.poll()
    rid = app.ex.run_id()
    assert rid and "13" not in core.acks
    app.close()                                           # power cut
    app2 = make(configured=False)                         # boots configured, same flash
    core.fail_acks = False
    app2.poll()
    assert core.acks["13"] == {"ok": True, "run": rid}
    assert turns(app2, 600, until=lambda: not app2.ex.active() and app2.journal.pending() == 0)
    utime.advance(120000)
    turns(app2, 20)
    assert runs_started(core, app2) == {rid}


def test_power_cut_between_starting_the_run_and_remembering_the_ack_runs_once(make, core):
    core.commands = [{"id": 14, "action": "run_now", "protocol": "short", "version": 2}]

    class Died(BaseException):
        pass

    app = make()

    def die(cid, body):
        raise Died()
    app._remember = die                                   # power cut right after the run was saved
    with pytest.raises(Died):
        app.poll()
    rid = app.ex.run_id()
    assert rid and "14" not in core.acks
    app.close()
    app2 = make(configured=False)
    app2.poll()
    assert core.acks.get("14") == {"ok": True, "run": rid}
    assert turns(app2, 600, until=lambda: not app2.ex.active() and app2.journal.pending() == 0)
    utime.advance(120000)
    turns(app2, 20)
    assert runs_started(core, app2) == {rid}


def test_reset_button_held_during_a_long_action_stops_it_and_resets(make, core):
    long_stir = copy.deepcopy(SHORT)
    long_stir["steps"][1] = {"id": "mix", "type": "stir", "on": "tower", "cell": "t", "rpm": 400, "s": 600}
    app = make()
    seen = {}

    def hook():
        if "pressed" not in seen and app.hal.stirrers and any(v > 0 for v in app.hal.stirrers.values()):
            seen["pressed"] = utime.ticks_ms()
            app.button_state.pressed = True               # the person holds the button while the stirrer runs
    all_off = app.hal.all_off

    def switched_off():
        if "pressed" in seen:
            seen.setdefault("off", utime.ticks_ms())
        all_off()
    app.hal.all_off = switched_off
    utime.on_advance(hook)
    app.ex.start(long_stir)
    assert turns(app, 200, until=lambda: app.mode == "setup")
    held = utime.ticks_diff(seen["off"], seen["pressed"])
    assert 10000 <= held <= 10500, held                   # stopped at 10 s, not when the 600 s stir would end
    assert not app.hal.any_on()
    assert not app.settings.configured() and app.settings.get("wifi_ssid") is None
    assert not app.ex.active() and app.journal.pending() == 0 and app.settings.load_config() is None
