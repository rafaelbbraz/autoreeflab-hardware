"""Step 13 (STANDALONE.md): the failure journeys of the standalone tower, end to end. pc.py (the whole tower, fake HAL)
runs in another process with the real clock against the fake Core over real HTTP; a "power cut" is SIGKILL.
  1. wrong home Wi-Fi password in the portal         2. bad / expired / rate-limited pairing code
  3. the internet drops in the middle of a run       4. the Core is down when the tower boots
  5. token revoked in the middle of a run            6. power cut in the middle of a run (resumable or not)
  7. no NTP: the time comes from the Core's server_time
(the button, the backoff timing, Wi-Fi drops and lost acks are in test_standalone.py, with the fake clock)"""
import copy
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import pytest
import utime

import validate
from arl.portal_text import TEXT
from arl.timebase import iso, parse_iso
from fake_core import FakeCore
from tower_process import (DEVICE_ID, Tower, assert_nothing_lost, journal_files, provision, read, state_chain,
                           wait)

QUICK = {
    "protocol": "quick", "version": 1, "contract": "2.1", "requires": {"tower": ">=2.0"},
    "reagents": [], "calibrations": [],
    "steps": [
        {"id": "sample", "type": "dose", "on": "tower", "cell": "t", "channel": 1, "source": "sample", "mass_g": 2.0,
         "tolerance_g": 0.1},
        {"id": "hold", "type": "stir", "on": "tower", "cell": "t", "rpm": 400, "s": 4, "resumable": True},
        {"id": "read", "type": "read", "on": "tower", "cell": "t", "channels": ["ph", "temperature", "mass"]},
        {"id": "discard", "type": "drain", "on": "tower", "cell": "t", "leave_mL": 0, "resumable": True}],
    "limits": {"max_duration_min": 10}, "failures": {"retry_step": 0, "then": "abort_with_rinse"},
}


@pytest.fixture
def core():
    utime.use_real()
    c = FakeCore()
    c.codes = {"GOOD1234": "ok"}
    c.protocols = [QUICK]
    c.poll_s = 1
    yield c
    c.close()


def now_ms():
    return int(time.time() * 1000)


def portal(tw):
    port = int(tw.expect(["PORTAL"])[1])
    tw.expect(["MODE", "setup"])
    return "http://127.0.0.1:%d" % port


def setup(base, **form):
    return urllib.request.urlopen(base + "/setup", timeout=30, data=urllib.parse.urlencode(form).encode()).read().decode()


def status(base):
    return json.loads(urllib.request.urlopen(base + "/status", timeout=5).read())


def run_events(core, run):
    return sorted((e for e in list(core.events.values()) if e.get("run") == run), key=lambda e: e["seq"])


def arrived(core, run, to):
    return any(e["type"] == "state" and e["body"]["to"] == to for e in run_events(core, run))


def in_step(data, label, state="awaiting_ack"):
    r = read(data, "run.json")
    return bool(r) and r["state"] == state and (r["ctx"].get("pending_cmd") or {}).get("label") == label


# ============================================================================================ 1. wrong Wi-Fi password
def test_wrong_wifi_password_stays_in_setup_and_the_right_one_works(core, tmp_path):
    tw = Tower(tmp_path, core.url, "--setup", "--fake-wifi", "home:secret", "--fake-wifi", "neighbour:other")
    try:
        base = portal(tw)
        page = setup(base, ssid="home", password="wrong", code="GOOD1234")
        assert TEXT["errors"]["wifi_failed"] in page and 'name="code"' in page
        assert status(base)["error"] == "wifi_failed"
        assert core.claims == [] and "GOOD1234" in core.codes            # the code was not spent
        s = read(tmp_path, "settings.json") or {}
        assert not s.get("token") and not s.get("wifi_ssid")
        assert tw.silent(["MODE", "normal"], 4)                         # stays in setup mode (portal still answers)
        page = setup(base, ssid="home", password="secret", code="GOOD1234")
        assert TEXT["done_title"] in page
        tw.expect(["MODE", "normal"])
        s = read(tmp_path, "settings.json")
        assert s["wifi_ssid"] == "home" and s["wifi_password"] == "secret" and s["token"] in core.tokens
        assert wait(lambda: core.config_hits > 0, 10)
    finally:
        tw.kill()


# ============================================================================================ 2. bad pairing codes
def test_bad_pairing_codes_show_the_message_save_nothing_and_a_fresh_code_works(core, tmp_path):
    core.codes = {"OLD12345": "expired", "USED1234": "ok", "FRESH234": "ok"}
    core.claim({"code": "USED1234", "device_id": "tower-aaaaaaaaaaaa", "kind": "tower", "model": "m"})  # spent elsewhere
    tw = Tower(tmp_path, core.url, "--setup")
    try:
        base = portal(tw)
        for code, error in [("OLD12345", "expired_code"), ("USED1234", "invalid_code"), ("NOPE2345", "invalid_code")]:
            page = setup(base, ssid="home", password="pw", code=code)
            assert TEXT["errors"][error] in page, error
            assert status(base)["error"] == error
        core.rate_limited = True
        page = setup(base, ssid="home", password="pw", code="FRESH234")
        assert TEXT["errors"]["rate_limited"] in page and status(base)["error"] == "rate_limited"
        assert "FRESH234" in core.codes
        s = read(tmp_path, "settings.json") or {}
        assert not s.get("token") and not s.get("wifi_ssid")            # nothing saved
        assert list(core.tokens.values()) == ["tower-aaaaaaaaaaaa"]
        assert tw.silent(["MODE", "normal"], 4)
        core.rate_limited = False
        assert TEXT["done_title"] in setup(base, ssid="home", password="pw", code="FRESH234")
        tw.expect(["MODE", "normal"])
        assert core.tokens[read(tmp_path, "settings.json")["token"]] == DEVICE_ID
    finally:
        tw.kill()


# ============================================================================== 3. the internet drops in the middle
def test_internet_drops_mid_run_the_run_finishes_locally_and_nothing_is_lost_or_duplicated(core, tmp_path):
    provision(tmp_path, core)
    core.commands = [{"id": 1, "action": "run_now", "protocol": "quick", "version": 1}]
    tw = Tower(tmp_path, core.url)
    try:
        tw.expect(["MODE", "normal"])
        assert wait(lambda: "1" in core.acks, 15)
        run = core.acks["1"]["run"]
        assert wait(lambda: in_step(tmp_path, "hold"), 30)
        core.down()                                                     # router or Core gone
        assert wait(lambda: (read(tmp_path, "run.json") or {}).get("state") == "completed", 60)
        assert journal_files(tmp_path) and not arrived(core, run, "completed")
        core.drop_upload_responses = 1                                  # the first answer after the return is lost
        core.up()
        assert wait(lambda: arrived(core, run, "completed") and not journal_files(tmp_path), 90)
        assert core.duplicates > 0                                      # the lost answer made the tower send again…
        evs = core.all_events()
        assert_nothing_lost(evs)                                        # …and the Core kept each event once
        assert state_chain(evs, run)[-1] == ("finishing", "completed")
        assert not validate.errors("event", {"edge": DEVICE_ID, "events": evs[:500]})
        assert len([e for e in evs if e["type"] == "state" and e["body"]["to"] == "completed"]) == 1
    finally:
        tw.kill()


# ================================================================================== 4. the Core is down at boot
def test_core_down_at_boot_the_schedule_still_runs_and_uploads_when_the_core_returns(core, tmp_path):
    slot = iso(now_ms() - 60000)
    sched = [{"id": 5, "protocol": "quick", "version": 1, "every_h": 6, "next_at": slot}]
    core.schedules = sched
    provision(tmp_path, core, config={"poll_s": 1, "protocols": [QUICK], "schedules": sched})
    core.down()
    tw = Tower(tmp_path, core.url)
    try:
        tw.expect(["MODE", "normal"])
        assert wait(lambda: (read(tmp_path, "run.json") or {}).get("state") == "completed", 60)  # NTP time, Core down
        assert core.config_hits == 0 and journal_files(tmp_path)
        core.up()
        assert wait(lambda: core.config_hits > 0 and not journal_files(tmp_path), 90)
        evs = core.all_events()
        assert_nothing_lost(evs)
        runs = {e["run"] for e in evs if e["type"] == "state" and e["body"]["to"] == "scheduled"}
        assert len(runs) == 1                                           # one run for the slot, not one per retry
        assert state_chain(evs, runs.pop())[-1] == ("finishing", "completed")
        time.sleep(2)
        assert (read(tmp_path, "run.json") or {}).get("state") == "completed"   # the same slot does not run again
    finally:
        tw.kill()


# ================================================================================ 5. token revoked in the middle
def test_token_revoked_mid_run_clears_the_old_owner_data_and_the_new_owner_starts_clean(core, tmp_path):
    p = copy.deepcopy(QUICK)
    p["steps"][1]["s"] = 8
    core.protocols = [p]
    provision(tmp_path, core)
    core.commands = [{"id": 1, "action": "run_now", "protocol": "quick", "version": 1}]
    tw = Tower(tmp_path, core.url)
    try:
        tw.expect(["MODE", "normal"])
        assert wait(lambda: "1" in core.acks, 15)
        old_run = core.acks["1"]["run"]
        assert wait(lambda: in_step(tmp_path, "hold"), 30)
        core.revoke()                                                   # "Remove device" in the app
        base = portal(tw)
        s = read(tmp_path, "settings.json")
        assert "token" not in s and s["device_id"] == DEVICE_ID and s["core_url"] == core.url
        assert not journal_files(tmp_path)                              # the old owner's events are gone
        assert read(tmp_path, "run.json") is None and read(tmp_path, "config.json") is None
        assert status(base)["state"] == "waiting"
        core.codes["NEWOWNER"] = "ok"                                   # resold: the new owner pairs it
        core.protocols, core.commands = [], []
        assert TEXT["done_title"] in setup(base, ssid="home", password="pw", code="NEWOWNER")
        tw.expect(["MODE", "normal"])
        new_token = read(tmp_path, "settings.json")["token"]
        hits = core.config_hits
        assert wait(lambda: core.config_hits >= hits + 3, 15)
        assert read(tmp_path, "run.json") is None                       # the old run never resumes
        sent_new = [i for t, ids in core.uploads if t == new_token for i in ids]
        assert not [i for i in sent_new if core.events[i].get("run") == old_run]
    finally:
        tw.kill()


# ============================================================================ 6. power cut in the middle of a run
@pytest.mark.parametrize("resumable", [True, False])
def test_power_cut_mid_run_resumes_or_aborts_with_rinse_without_duplicates(core, tmp_path, resumable):
    p = copy.deepcopy(QUICK)
    p["steps"][1]["resumable"] = resumable
    core.protocols = [p]
    provision(tmp_path, core)
    core.commands = [{"id": 1, "action": "run_now", "protocol": "quick", "version": 1}]
    tw = Tower(tmp_path, core.url)
    try:
        tw.expect(["MODE", "normal"])
        assert wait(lambda: "1" in core.acks, 15)
        run = core.acks["1"]["run"]
        assert wait(lambda: in_step(tmp_path, "hold"), 30)
        tw.kill()                                                       # power cut while the stirrer runs
        tw = Tower(tmp_path, core.url)
        tw.expect(["MODE", "normal"])
        end = "completed" if resumable else "aborted"
        assert wait(lambda: arrived(core, run, end) and not journal_files(tmp_path), 90)
        time.sleep(1.5)                                                 # a few more polls: the command is not run again
        evs = core.all_events()
        assert_nothing_lost(evs)
        assert not validate.errors("event", {"edge": DEVICE_ID, "events": evs[:500]})
        assert len({e["run"] for e in evs if e["type"] == "state" and e["body"]["to"] == "scheduled"}) == 1
        chain = state_chain(evs, run)
        assert ("running", "recovering") in chain
        restarts = [e for e in evs if e["type"] == "alert" and e["body"]["event"] == "restart"]
        assert len(restarts) == 2
        if resumable:
            assert ("recovering", "running") in chain and chain[-1] == ("finishing", "completed")
            assert [e["body"].get("step") for e in run_events(core, run) if e["type"] == "command"].count("hold") == 2
        else:
            failed = [e for e in run_events(core, run) if e["type"] == "state" and e["body"]["to"] == "failed"]
            assert failed[-1]["body"]["code"] == "restart"
            assert chain[-3:] == [("recovering", "failed"), ("failed", "finishing"), ("finishing", "aborted")]
            steps = [e["body"].get("step") for e in run_events(core, run) if e["type"] == "command"]
            assert "cleanup.0" in steps and "cleanup.1" in steps and "read" not in steps
    finally:
        tw.kill()


# ===================================================================================== 7. no NTP: the Core's time
def test_no_ntp_the_schedule_waits_for_the_core_time_and_events_get_real_timestamps(core, tmp_path):
    t_boot = now_ms()
    sched = [{"id": 6, "protocol": "quick", "version": 1, "every_h": 6, "next_at": iso(t_boot - 60000)}]
    core.schedules = sched
    provision(tmp_path, core, config={"poll_s": 1, "protocols": [QUICK], "schedules": sched})
    core.down()
    tw = Tower(tmp_path, core.url, "--no-ntp")
    try:
        tw.expect(["MODE", "normal"])
        time.sleep(4)
        assert read(tmp_path, "run.json") is None                       # no valid time: the slot does not start
        t_up = now_ms()
        core.up()
        assert wait(lambda: any(e["type"] == "state" and e["body"]["to"] == "completed"
                                for e in list(core.events.values())) and not journal_files(tmp_path), 90)
        evs = core.all_events()
        assert_nothing_lost(evs)
        restart = next(e for e in evs if e["type"] == "alert" and e["body"]["event"] == "restart")
        t_restart = parse_iso(restart["t"])
        assert t_boot - 2000 <= t_restart <= t_up                       # recorded without time, dated by the uptime
        scheduled = next(e for e in evs if e["type"] == "state" and e["body"]["to"] == "scheduled")
        assert parse_iso(scheduled["t"]) >= t_up - 1000                 # started only after the Core gave the time
        assert all(abs(parse_iso(e["t"]) - now_ms()) < 120000 for e in evs)
        assert datetime.now(timezone.utc).year == int(evs[-1]["t"][:4])
    finally:
        tw.kill()
