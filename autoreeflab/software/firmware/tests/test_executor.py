"""Step 9: the local protocol executor . It drives the firmware Core through the same
contract command path (in memory), records the same contract 2.0 events and resumes after a restart."""
import copy
import json
import os

import pytest

import validate
from arl import startup
from arl.executor import Executor
from arl.hal_fake import HalFake
from arl.journal import Journal
from arl.timebase import TimeSync, parse_iso
from arl.transport import MemoryTransport

DEV = "tower-223344556677"

KH = {
    "protocol": "kh-short", "version": 1, "contract": "2.0", "requires": {"tower": ">=2.0"},
    "reagents": ["KH TIT"], "calibrations": [],
    "steps": [
        {"id": "rinse", "type": "rinse", "on": "tower", "cell": "t", "cycles": 1, "resumable": True},
        {"id": "purge", "type": "purge", "on": "tower", "cell": "t", "channel": 1, "times": 1, "resumable": True},
        {"id": "sample", "type": "dose", "on": "tower", "cell": "t", "channel": 1, "source": "sample", "mass_g": 8.2,
         "tolerance_g": 0.1},
        {"id": "stir", "type": "stir", "on": "tower", "cell": "t", "rpm": 400},
        {"id": "rest", "type": "wait", "s": 3, "resumable": True},
        {"id": "titrate", "type": "repeat", "until": "end_of_curve", "delta_mV": 250, "max_steps": 150, "substeps": [
            {"type": "dose", "on": "tower", "cell": "t", "channel": 6, "source": "KH TIT", "mass_g": 0.05},
            {"type": "wait_stable", "on": "tower", "cell": "t", "channel": "ph", "drift_mV_s": 0.5, "window_s": 1,
             "max_s": 10},
            {"type": "read", "on": "tower", "cell": "t", "channels": ["ph", "temperature", "mass"]}]},
        {"id": "discard", "type": "drain", "on": "tower", "cell": "t", "leave_mL": 6, "resumable": True}],
    "limits": {"max_duration_min": 120, "temperature_C": [18, 30]},
    "failures": {"retry_step": 1, "then": "abort_with_rinse"},
}


class Tower:
    """one tower 'boot': config + fake HAL + Core + journal + executor sharing the same flash folder"""

    def __init__(self, tmp_path, hal=None):
        cfg = startup.config("tower")
        cfg.RINSE_STIR_S, cfg.DRAIN_STALL_S, cfg.SETTLE_MS = 1, 2, 150
        self.hal = hal or HalFake(cfg)
        self.tr = MemoryTransport()
        self.core = startup.assemble(cfg, self.hal, self.tr)
        self.ts = TimeSync()
        self.ts.set_ms(parse_iso("2026-12-20T10:00:00Z"), "ntp")
        self.journal = Journal(str(tmp_path / "journal"), DEV, self.ts)
        self.ex = Executor(self.core, self.tr, self.journal, str(tmp_path / "run.json"), now_ms=self.ts.now_ms)

    def events(self):
        return list(self.journal.events())


def valid(evs):
    for i in range(0, len(evs), 500):
        e = validate.errors("event", {"edge": DEV, "events": evs[i:i + 500]})
        assert not e, e[:3]


def states(evs):
    return [(e["body"]["from"], e["body"]["to"]) for e in evs if e["type"] == "state"]


def test_kh_run_completes_with_the_edge_events(tmp_path):
    t = Tower(tmp_path)
    rid = t.ex.start(KH)
    assert t.ex.run() == "completed"
    evs = t.events()
    valid(evs)
    assert all(e["run"] == rid and e["device"] == "tower" for e in evs)
    assert states(evs)[:3] == [(None, "scheduled"), ("scheduled", "preparing"), ("preparing", "running")]
    assert states(evs)[-2:] == [("running", "finishing"), ("finishing", "completed")]
    st = [e for e in evs if e["type"] == "state"]
    assert set(st[0]["body"]) == {"from", "to", "protocol", "version", "step"} and st[0]["body"]["protocol"] == "kh-short"
    cmds = [e for e in evs if e["type"] == "command"]
    assert cmds[0]["body"] == {"id": cmds[0]["body"]["id"], "action": "state", "args": {}}
    assert cmds[1]["body"]["step"] == "rinse" and cmds[1]["cell"] == "t" and cmds[1]["body"]["args"]["cycles"] == 1
    doses = [e for e in evs if e["type"] == "dose"]
    assert doses[0]["body"]["step"] == "sample" and "iter" not in doses[0]["body"]
    assert set(doses[0]["body"]) == {"command", "step", "channel", "source", "requested_mass_g", "mass_g"}
    tit = [d for d in doses if d["body"]["channel"] == 6]
    assert tit[0]["body"]["step"] == "titrate.0" and tit[0]["body"]["iter"] == 0 and tit[1]["body"]["iter"] == 1
    reads = [e for e in evs if e["type"] == "reading" and e["body"].get("step") == "titrate.2"]
    assert reads and all(e["body"]["raw"] is True and e["cell"] == "t" for e in reads)
    mv = [e["body"]["data"]["ph_mV"] for e in reads]
    assert mv[-1] - mv[0] >= 250
    acks = [e for e in evs if e["type"] == "ack"]
    assert all(set(a["body"]) == {"id", "ok", "t_ms", "res"} for a in acks)
    assert not [e for e in evs if e["type"] == "error"]
    assert not os.path.exists(tmp_path / "run.json") or json.load(open(tmp_path / "run.json"))["state"] == "completed"
    assert not t.ex.active()


def test_temperature_out_of_the_limits_aborts_with_rinse(tmp_path):
    t = Tower(tmp_path)
    t.hal.temperature = 35.0
    p = copy.deepcopy(KH)
    p["failures"] = {"retry_step": 0, "then": "abort_with_rinse"}
    t.ex.start(p)
    assert t.ex.run() == "aborted"
    evs = t.events()
    valid(evs)
    s = states(evs)
    assert ("running", "failed") in s and ("failed", "finishing") in s and s[-1] == ("finishing", "aborted")
    failed = next(e for e in evs if e["type"] == "state" and e["body"]["to"] == "failed")
    assert failed["body"]["code"] == "limit" and "temperature" in failed["body"]["reason"]
    clean = [e["body"]["step"] for e in evs if e["type"] == "command" and e["body"].get("step", "").startswith("cleanup")]
    assert clean == ["cleanup.0", "cleanup.1"]
    assert t.hal.cells["t"]["kg"] < 0.001


def test_rejected_command_records_an_error_and_retries_a_resumable_step(tmp_path):
    t = Tower(tmp_path)
    p = copy.deepcopy(KH)
    p["steps"] = [{"id": "rinse", "type": "rinse", "on": "tower", "cell": "t", "cycles": 1, "resumable": True}]
    t.hal.sensor_failure = "scale"
    t.ex.start(p)
    assert t.ex.run() == "aborted"
    evs = t.events()
    valid(evs)
    errors = [e for e in evs if e["type"] == "error"]
    assert errors and errors[0]["body"]["response"]["code"] == "sensor" and "crc" not in errors[0]["body"]["response"]
    s = states(evs)
    assert s.count(("running", "failed")) == 2 and ("failed", "running") in s      # retry_step 1, then gives up


def test_max_steps_is_a_limit_failure(tmp_path):
    t = Tower(tmp_path)
    p = copy.deepcopy(KH)
    p["steps"][5]["max_steps"] = 2
    p["failures"] = {"retry_step": 0, "then": "abort"}
    t.ex.start(p)
    assert t.ex.run() == "aborted"
    evs = t.events()
    failed = next(e for e in evs if e["type"] == "state" and e["body"]["to"] == "failed")
    assert failed["body"]["code"] == "limit" and "2 steps" in failed["body"]["reason"]
    assert len([e for e in evs if e["type"] == "dose" and e["body"]["channel"] == 6]) == 2


def test_unknown_step_or_device_never_starts(tmp_path):
    t = Tower(tmp_path)
    p = copy.deepcopy(KH)
    p["steps"][0]["type"] = "dance"
    with pytest.raises(ValueError):
        t.ex.start(p)
    p = copy.deepcopy(KH)
    p["steps"][5]["until"] = "forever"
    with pytest.raises(ValueError):
        t.ex.start(p)
    assert t.events() == [] and not t.ex.active()


def test_protocol_for_another_device_aborts_in_preparation(tmp_path):
    t = Tower(tmp_path)
    p = copy.deepcopy(KH)
    p["requires"] = {"probes": ">=2.0"}
    t.ex.start(p)
    assert t.ex.run() == "aborted"
    assert states(t.events())[-2:] == [("preparing", "failed"), ("failed", "aborted")]


def test_restart_in_the_middle_of_the_titration_aborts_with_rinse(tmp_path):
    t = Tower(tmp_path)
    t.ex.start(KH)
    for _ in range(200):
        t.ex.step()
        if t.ex.label().startswith("titrate.") and t.ex.ctx()["pos"]["iter"] >= 3:
            break
    assert t.ex.state == "running"
    t2 = Tower(tmp_path, hal=t.hal)              # power cut: new Core (new boot), same flash, same liquid
    assert t2.ex.active()
    assert t2.ex.run() == "aborted"
    evs = t2.events()
    valid(evs)
    s = states(evs)
    assert ("running", "recovering") in s and ("recovering", "failed") in s and s[-1] == ("finishing", "aborted")
    failed = [e for e in evs if e["type"] == "state" and e["body"]["to"] == "failed"][-1]
    assert failed["body"]["code"] == "restart"
    seqs = [e["seq"] for e in evs]
    assert seqs == sorted(seqs) and len(set(seqs)) == len(seqs)


def test_restart_in_a_resumable_step_starts_the_step_over(tmp_path):
    t = Tower(tmp_path)
    p = copy.deepcopy(KH)
    t.ex.start(p)
    t.ex.step()                                   # prepare → running
    class Died(BaseException):
        pass

    def die(point):
        if point == "recorded":
            raise Died()
    t.ex.death = die                              # power cut right after recording the rinse command
    with pytest.raises(Died):
        t.ex.step()
    assert t.ex.state == "awaiting_ack"
    t2 = Tower(tmp_path, hal=t.hal)
    t2.ex.step()                                  # recovery
    evs = t2.events()
    rec = [e for e in evs if e["type"] == "state" and e["body"]["from"] == "recovering"][-1]
    assert rec["body"]["to"] == "running" and "starts over" in rec["body"]["reason"]
    assert t2.ex.run() == "completed"
    valid(t2.events())


def test_finished_run_file_does_not_resume(tmp_path):
    t = Tower(tmp_path)
    p = copy.deepcopy(KH)
    p["steps"] = [{"id": "rest", "type": "wait", "s": 1}]
    t.ex.start(p)
    assert t.ex.run() == "completed"
    assert not Tower(tmp_path).ex.active()


def test_executor_sends_the_step_tolerance_in_the_dose_command(tmp_path):
    t = Tower(tmp_path)
    t.ex.start({**KH, "steps": [s for s in KH["steps"] if s.get("id") in ("sample",)]})
    assert t.ex.run() == "completed"
    cmd = next(e for e in t.events() if e["type"] == "command" and e["body"].get("step") == "sample")   # the verify `state` commands have no step
    assert cmd["body"]["args"]["tolerance_g"] == next(s for s in KH["steps"] if s.get("id") == "sample")["tolerance_g"]
