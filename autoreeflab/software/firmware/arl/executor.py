# executor.py — local protocol executor of a standalone instrument (STANDALONE.md, step 9), in MicroPython; it records
# the contract 2.1 events.
#
# States: scheduled → preparing → running ⇄ awaiting_ack → finishing → completed, with failed (transient), aborted,
# paused and recovering (after a restart). Steps: rinse, purge, dose, stir, drain, read, rotate (commands), wait,
# wait_stable, repeat (until end_of_curve with delta_mV; times; color_change with ratio/delta_rel/after_steps; max_steps). Limits: max_duration_min, temperature_C, the dose
# tolerance_g. Failures: retry_step (resumable steps only), then abort | abort_with_rinse | pause.
#
# Commands go to the firmware Core through the contract command path: a signed `cmd` line is fed to a
# MemoryTransport and Core.step() runs it, so the interlocks, the id memory and the safety are exactly the same; the
# tel/evt/ack/err lines that come back are parsed and turned into events. "Record before acting": the
# `command` event and the run file (with the pending command) are written BEFORE the command runs. The run file
# (JSON, atomic) lets the run resume after a restart; the instrument always restarts with the tower, so a pending
# command is lost: a resumable step starts over, a non-resumable one fails (→ the protocol's `failures`).
# step() runs one unit and returns, so the caller (standalone.py) keeps serving the network between units.
import json
from arl import clock, jsonc
from arl.settings import read_json, write_json, remove
from arl.timebase import uuid7
import arl

STOPPED = ("completed", "aborted", "paused")
ACTION_OF_STEP = {
    "rinse": ("rinse", ("cell", "cycles", "acid")),
    "dose": ("dose", ("cell", "channel", "mass_g", "volume_uL", "tolerance_g")),
    "purge": ("purge", ("cell", "channel", "times")),
    "stir": ("stir", ("cell", "rpm", "s")),
    "drain": ("drain", ("cell", "leave_mL")),
    "read": ("read", ("cell", "channels")),
    "rotate": ("rotate", ("drawer",)),
}
DEFAULT_ARGS = {"rinse": {"cycles": 1}, "purge": {"times": 1}}
READ_CHANNEL = {"ph": "ph_mV", "temperature": "temperature_C", "mass": "mass_g", "orp": "orp_mV", "ec": "ec_mS"}
EVT_ALERT = ("leak", "door_open", "door_closed", "safe_state", "restart", "no_sample")
STABLE_INTERVAL_MS = 1000       # between readings in wait_stable (1 s)
WAIT_SLICE_MS = 1000            # a `wait` step gives the loop back every second
MAX_PAUSE_S = 600               # stopped longer than this in a non-resumable step → fails on recovery
END_OF_CURVE_DELTA_MV = 320   # contract default: reaches the Gran window (pH 3.0-3.7)
COLOR_DELTA_REL = 0.5         # contract default: the indicator ratio moved 50 % (ESTIMATED)
COLOR_AFTER_STEPS = 8         # contract default: iterations after the turn (the plateau for the endpoint fit)


class StepFailure(Exception):
    def __init__(self, code, msg):
        Exception.__init__(self, "%s: %s" % (code, msg))
        self.code, self.msg = code, msg


def _end_of_curve(step, rep, it):
    first, last = rep.get("mv_initial"), rep.get("mv_last")
    return first is not None and last is not None and last - first >= step.get("delta_mV", END_OF_CURVE_DELTA_MV)


def _times(step, rep, it):
    return it + 1 >= step["max_steps"]


def _color_change(step, rep, it):
    """the AS7341 ratio (step `ratio`) moved delta_rel since the first reading; then after_steps more iterations"""
    first, last = rep.get("r_initial"), rep.get("r_last")
    if first is None or last is None:
        return False
    if "turned_at" not in rep and abs(last / first - 1) >= step.get("delta_rel", COLOR_DELTA_REL):
        rep["turned_at"] = it
    return "turned_at" in rep and it - rep["turned_at"] >= step.get("after_steps", COLOR_AFTER_STEPS)


CONDITIONS = {"end_of_curve": _end_of_curve, "times": _times, "color_change": _color_change}


def _version(s):
    return tuple(int(x) for x in s.split("."))


def _all_steps(proto):
    for s in proto["steps"]:
        yield s
        for sub in s.get("substeps", []):
            yield sub


def check_protocol(proto):
    """light check (no jsonschema on the Pico; the Core only serves contract-valid protocols). ValueError if bad."""
    if not isinstance(proto, dict) or not proto.get("steps") or "protocol" not in proto or "version" not in proto:
        raise ValueError("protocol without protocol/version/steps")
    for s in _all_steps(proto):
        t = s.get("type")
        if t == "repeat":
            if s.get("until") not in CONDITIONS or not s.get("substeps"):
                raise ValueError("unknown `until` condition: %s" % s.get("until"))
            if s["until"] == "color_change" and len(s.get("ratio") or []) != 2:
                raise ValueError("color_change needs `ratio` (2 AS7341 channels)")
        elif t not in ACTION_OF_STEP and t not in ("wait", "wait_stable"):
            raise ValueError("step %s is not executable" % t)


class Executor:
    def __init__(self, core, transport, journal, path, now_ms=None, max_pause_s=MAX_PAUSE_S):
        self.core, self.tr, self.journal, self.path = core, transport, journal, path
        self.device = core.cfg.DEV
        self.now_ms = now_ms or (lambda: None)
        self.max_pause_s = max_pause_s
        self.uptime = clock.Uptime()
        self.msg_seq = 0
        self.death = None               # tests: death(point) may raise to simulate a power cut
        self.r = read_json(path)
        self.needs_recovery = bool(self.r) and self.r.get("state") not in STOPPED and self.r.get("state") != "scheduled"
        if self.r:
            self.r["ctx"]["last_up"] = self.uptime()

    # ===================================================================================================== API
    @property
    def state(self):
        return self.r["state"] if self.r else None

    def active(self):
        return bool(self.r) and self.r["state"] not in STOPPED

    def ctx(self):
        return self.r["ctx"]

    def run_id(self):
        return self.r["id"] if self.r else None

    def started_by(self, command):
        """True when the current (or last) run was started by this Core command"""
        return bool(self.r) and command is not None and self.r.get("command") == command

    def label(self):
        if not self.active() or self._current_step() is None and self.r["ctx"]["phase"] == "protocol":
            return ""
        return self._unit()[1]

    def clear(self):
        """forgets the run (factory reset / device removed)"""
        remove(self.path)
        self.r, self.needs_recovery = None, False

    def start(self, proto, command=None):
        """schedules a run (ValueError if the protocol cannot run here or one is already running) → run id.
        `command`: id of the Core command that asked for it, kept in the run file (a power cut before the ack is
        remembered must not start the same command twice)."""
        if self.active():
            raise ValueError("a run is already active: %s" % self.r["id"])
        check_protocol(proto)
        now = self.now_ms()
        rid = uuid7(now if now is not None else self.uptime())
        self.r = {"id": rid, "state": "scheduled", "proto": proto, "command": command,
                  "ctx": {"pos": {"step": 0, "iter": 0, "substep": 0}, "sub": {}, "rep": {}, "n_cmd": 0,
                          "pending_cmd": None, "step_attempts": 0, "phase": "protocol", "cleanup": None,
                          "reason": None, "elapsed_ms": 0, "start": None, "last_up": self.uptime(),
                          "last_wall": now}}
        self.needs_recovery = False
        self._event("state", {"from": None, "to": "scheduled", "protocol": proto["protocol"],
                              "version": proto["version"], "step": None})
        self._save()
        return rid

    def step(self):
        """runs one unit (or one slice of a wait) and returns the state"""
        r = self.r
        if not r or r["state"] in STOPPED:
            return self.state
        if self.needs_recovery:
            self.needs_recovery = False
            self._recover()
        elif r["state"] == "scheduled":
            self._prepare()
        elif r["state"] == "finishing" and r["ctx"]["phase"] == "protocol":
            self._transition("completed")
        else:
            self._one_unit()
        return self.state

    def run(self):
        while self.active():
            self.step()
        return self.state

    # ============================================================================================= persistence
    def _tick(self):
        ctx = self.r["ctx"]
        up = self.uptime()
        ctx["elapsed_ms"] += max(0, up - ctx["last_up"])
        ctx["last_up"] = up
        now = self.now_ms()
        if now is not None:
            ctx["last_wall"] = now

    def _save(self, state=None):
        self._tick()
        if state:
            self.r["state"] = state
        write_json(self.path, self.r)

    def _event(self, type_, body, cell=None):
        self.journal.record(type_, body, run=self.r["id"], device=self.device, cell=cell)

    def _base(self):
        return "finishing" if self.r["ctx"]["phase"] == "cleanup" else "running"

    def _state_event(self, from_, to, reason=None, extra=None):
        st = self._current_step()
        body = {"from": from_, "to": to, "protocol": self.r["proto"]["protocol"],
                "version": self.r["proto"]["version"], "step": st.get("id") if st else None}
        if extra:
            for k in extra:
                body[k] = extra[k]
        if reason:
            body["reason"] = reason
        self._event("state", body)

    def _transition(self, to, reason=None, extra=None):
        self._transitions([(to, reason, extra)])

    def _transitions(self, changes):
        for to, reason, extra in changes:
            from_ = self.r["state"]
            self.r["state"] = to
            self._state_event(from_, to, reason, extra)
        self._save()

    # =================================================================================================== steps
    def _current_step(self):
        steps, pos = self.r["proto"]["steps"], self.r["ctx"]["pos"]
        return steps[pos["step"]] if pos["step"] < len(steps) else None

    def _unit(self):
        ctx = self.r["ctx"]
        if ctx["phase"] == "cleanup":
            cl = ctx["cleanup"]
            return cl["queue"][cl["i"]], "cleanup.%d" % cl["i"]
        st = self._current_step()
        if st["type"] == "repeat":
            p = ctx["pos"]["substep"]
            return st["substeps"][p], "%s.%d" % (st.get("id", ctx["pos"]["step"]), p)
        return st, st.get("id", str(ctx["pos"]["step"]))

    def _advance(self):
        ctx = self.r["ctx"]
        ctx["sub"] = {}
        if ctx["phase"] == "cleanup":
            ctx["cleanup"]["i"] += 1
            return "aborted" if ctx["cleanup"]["i"] >= len(ctx["cleanup"]["queue"]) else None
        st, pos = self._current_step(), ctx["pos"]
        if st["type"] == "repeat":
            pos["substep"] += 1
            if pos["substep"] < len(st["substeps"]):
                return None
            pos["substep"] = 0
            if CONDITIONS[st["until"]](st, ctx["rep"], pos["iter"]):
                ctx["rep"]["steps"] = pos["iter"] + 1
            elif pos["iter"] + 1 >= st["max_steps"]:
                raise StepFailure("limit", "%s: %d steps without reaching %s" % (st.get("id"), st["max_steps"], st["until"]))
            else:
                pos["iter"] += 1
                return None
        pos["step"] += 1
        pos["iter"] = pos["substep"] = 0
        ctx["rep"], ctx["step_attempts"] = {}, 0
        return "finishing" if pos["step"] >= len(self.r["proto"]["steps"]) else None

    # ================================================================================================= prepare
    def _prepare(self):
        self._transition("preparing")
        ctx = self.r["ctx"]
        boots = {}
        try:
            for dev in self.r["proto"].get("requires", {}):
                req = self.r["proto"]["requires"][dev]
                if dev != self.device:
                    raise StepFailure("offline", "%s is not this instrument (%s)" % (dev, self.device))
                res = self._query()
                if _version(res.get("contract", "0.0")) < _version(req[2:]):
                    raise StepFailure("version", "%s: contract %s and the protocol requires %s" % (dev, res.get("contract"), req))
                boots[dev] = res.get("boot")
        except StepFailure as f:
            self._transitions([("failed", "%s: %s" % (f.code, f.msg), {"code": f.code}),
                               ("aborted", "did not pass preparation; nothing moved", None)])
            return
        ctx["start"] = ctx["elapsed_ms"]
        self._transition("running", extra={"verified": {"devices": boots},
                                           "not_verified": ["calibrations", "reagents", "power", "power_budget"]})

    # ================================================================================================= recover
    def _recover(self):
        """the tower restarted (new boot, id memory lost, everything off): resumable steps start over"""
        ctx = self.r["ctx"]
        previous = self.r["state"]
        now = self.now_ms()
        extra = {"pending_cmd": (ctx["pending_cmd"] or {}).get("id")}
        stopped_s = None
        if now is not None and ctx.get("last_wall") is not None:
            stopped_s = max(0, now - ctx["last_wall"]) / 1000
            extra["stopped_s"] = round(stopped_s, 3)
        if previous == "awaiting_ack":
            self.r["state"] = self._base()       # awaiting_ack is never an event: the chain goes on from running
        self._transition("recovering", "process restarted in %s" % previous, extra)
        if previous in ("preparing", "scheduled"):
            ctx["pending_cmd"] = None
            self._transition("scheduled", "preparation redone from the start")
            return
        unit, label = self._unit()
        st = unit if ctx["phase"] == "cleanup" else self._current_step()
        resumable = ctx["phase"] == "cleanup" or bool(st.get("resumable"))
        restarted = unit.get("on") == self.device or bool(ctx["pending_cmd"])
        if restarted:
            if resumable:
                ctx["pending_cmd"] = None
                self._restart_step()
                self._transition(self._base(), "%s restarted; resumable step %s starts over" % (self.device, label))
                return
            return self._fail(StepFailure("restart", "%s restarted in the middle of %s (not resumable)" % (self.device, label)))
        if not resumable and stopped_s is not None and stopped_s > self.max_pause_s:
            return self._fail(StepFailure("timeout", "stopped %d s in the middle of %s (not resumable)" % (stopped_s, label)))
        self._transition(self._base(), "continues where it stopped")

    def _restart_step(self):
        ctx = self.r["ctx"]
        ctx["sub"], ctx["rep"] = {}, {}
        if ctx["phase"] == "protocol":
            ctx["pos"]["iter"] = ctx["pos"]["substep"] = 0

    # ==================================================================================================== fail
    def _fail(self, f):
        ctx, proto = self.r["ctx"], self.r["proto"]
        ctx["pending_cmd"] = None
        changes = [("failed", "%s: %s" % (f.code, f.msg), {"code": f.code})]
        pol = proto.get("failures", {})
        st = self._current_step()
        if ctx["phase"] == "cleanup":
            changes.append(("aborted", "failed in the rinse too: %s" % f.msg, None))
        elif st and st.get("resumable") and ctx["step_attempts"] < pol.get("retry_step", 0):
            ctx["step_attempts"] += 1
            self._restart_step()
            changes.append(("running", "retries step %s (attempt %d)" % (st.get("id"), ctx["step_attempts"]), None))
        else:
            then = pol.get("then", "abort")
            ctx["reason"] = "%s: %s" % (f.code, f.msg)
            queue = self._cleanup_queue()
            if then == "pause":
                changes.append(("paused", ctx["reason"], None))
            elif then == "abort_with_rinse" and queue:
                ctx["phase"], ctx["sub"] = "cleanup", {}
                ctx["cleanup"] = {"queue": queue, "i": 0}
                changes.append(("finishing", "abort with rinse", None))
            else:
                changes.append(("aborted", ctx["reason"], None))
        self._transitions(changes)

    def _cleanup_queue(self):
        """drain + rinse of every cell the protocol used (tower); an instrument without cells (fluorometer: one
        cuvette) drains and rinses once if the protocol put liquid in it"""
        cells = []
        for s in _all_steps(self.r["proto"]):
            if s.get("on") == self.device and s.get("cell") and s["cell"] not in cells:
                cells.append(s["cell"])
            elif s.get("on") == self.device and not s.get("cell") and s.get("type") in ("dose", "purge", "rinse") \
                    and None not in cells and not self.core.cfg.CELLS:
                cells.append(None)
        queue = []
        for cell in cells:
            drain = {"type": "drain", "on": self.device, "leave_mL": 0}
            rinse = {"type": "rinse", "on": self.device, "cycles": 2}
            if cell is not None:
                drain["cell"] = rinse["cell"] = cell
            queue += [drain, rinse]
        return queue

    # ================================================================================================ one unit
    def _one_unit(self):
        ctx, proto = self.r["ctx"], self.r["proto"]
        try:
            lim = proto.get("limits", {})
            self._tick()
            if ctx["phase"] == "protocol" and "max_duration_min" in lim and ctx["start"] is not None:
                if ctx["elapsed_ms"] - ctx["start"] > lim["max_duration_min"] * 60000:
                    raise StepFailure("timeout", "exceeded %s min" % lim["max_duration_min"])
            unit, label = self._unit()
            t = unit["type"]
            if t == "wait":
                return self._wait(unit)
            if t == "wait_stable":
                return self._wait_stable(unit, label)
            if t not in ACTION_OF_STEP:
                raise StepFailure("format", "step %s is not executable" % t)
            action, fields = ACTION_OF_STEP[t]
            args = dict(DEFAULT_ARGS.get(t, {}))
            for k in fields:
                if k in unit:
                    args[k] = unit[k]
            ack, extras = self._command(unit.get("on"), action, args, label)
            events, failure = self._events_from_reply(unit, label, ack, extras)
            self._close(ack, events, advance=failure is None)
            if failure:
                raise failure
        except StepFailure as f:
            self._fail(f)

    def idle(self, ms):
        """waits without a command: the Core keeps watching (leak…) and the watchdog is fed"""
        self.core.wait(ms)
        for m in self._drain():
            if m["type"] == "evt":
                self._event("alert" if m["event"] in EVT_ALERT else "reading",
                            {"event": m["event"], "data": m.get("data", {}), "t_ms": m["t_ms"]}, m.get("cell"))

    def _wait(self, unit):
        ctx = self.r["ctx"]
        if "until_ms" not in ctx["sub"]:
            ctx["sub"]["until_ms"] = ctx["elapsed_ms"] + int(unit.get("s", unit.get("max_s", 1)) * 1000)
            self._save()
        left = ctx["sub"]["until_ms"] - ctx["elapsed_ms"]
        if left > 0:
            self.idle(min(left, WAIT_SLICE_MS))
            self._tick()
            if ctx["sub"]["until_ms"] - ctx["elapsed_ms"] > 0:
                return
        self._close(None, [])

    def _wait_stable(self, unit, label):
        ctx = self.r["ctx"]
        channel = unit.get("channel", "ph")
        args = {"channels": [channel]}
        if unit.get("cell"):
            args["cell"] = unit["cell"]
        ack, extras = self._command(unit.get("on"), "read", args, label)
        events, failure = self._events_from_reply(unit, label, ack, extras)
        sub = ctx["sub"]
        now = self.uptime()
        key = READ_CHANNEL.get(channel, channel)
        value = None
        for m in extras:
            if m["type"] == "tel" and key in m.get("data", {}):
                value = m["data"][key]
                break
        if value is None and failure is None:
            failure = StepFailure("sensor", "%s: the reading did not bring %s" % (label, key))
        stable = exhausted = False
        if failure is None:
            if "start" not in sub:
                sub["start"] = now
            window_ms = unit.get("window_s", 1) * 1000
            hist = sub.setdefault("hist", [])
            ref = None
            for h in reversed(hist):
                if now - h[0] >= window_ms:
                    ref = h
                    break
            if ref is not None:
                dt = max(0.001, (now - ref[0]) / 1000)
                stable = abs(value - ref[1]) / dt <= unit.get("drift_mV_s", 0.1)
                del hist[:hist.index(ref)]
            hist.append([now, value])
            sub["last"], sub["readings"] = value, sub.get("readings", 0) + 1
            exhausted = (now - sub["start"]) / 1000 >= unit.get("max_s", 60)
            if exhausted and not stable:
                events.append(("alert", {"event": "not_stable", "step": label, "max_s": unit.get("max_s"),
                                         "last": value}, None))
        self._close(ack, events, advance=failure is None and (stable or exhausted))
        if failure:
            raise failure
        if not (stable or exhausted):
            self.idle(STABLE_INTERVAL_MS)

    # ================================================================================================ commands
    def _next_id(self):
        self.r["ctx"]["n_cmd"] += 1
        return "c-%s-%d" % (self.r["id"][-12:], self.r["ctx"]["n_cmd"])

    def _drain(self):
        out = [json.loads(x) for x in self.tr.outputs]
        del self.tr.outputs[:]
        return out

    def command(self, cid, action, args):
        """one command outside a run (standalone duties: periodic readings) → (ack or err, [tel/evt]).
        StepFailure when the Core gives no reply."""
        return self._send(cid, action, args)

    def _send(self, cid, action, args):
        """one command through the contract path: signed line → Core → reply lines. → (ack or err, [tel/evt])"""
        self._drain()
        self.msg_seq += 1
        self.tr.feed(jsonc.sign({"v": arl.CONTRACT, "dev": self.device, "seq": self.msg_seq, "type": "cmd",
                                 "id": cid, "action": action, "args": args}))
        self.core.step()
        reply, extras = None, []
        for m in self._drain():
            if m["type"] in ("ack", "err") and m.get("id") == cid:
                reply = m
            elif m["type"] in ("tel", "evt"):
                extras.append(m)
        if reply is None:
            raise StepFailure("timeout", "%s (%s) without a reply" % (cid, action))
        return reply, extras

    def _command(self, dev, action, args, label):
        """records before acting, runs, returns (ack, extras); an `err` reply becomes an error event + failure"""
        ctx = self.r["ctx"]
        if dev != self.device:
            raise StepFailure("offline", "%s is not this instrument" % dev)
        cid = self._next_id()
        ctx["pending_cmd"] = {"id": cid, "label": label}
        self._event("command", {"id": cid, "action": action, "args": args, "step": label}, args.get("cell"))
        self._save("awaiting_ack")
        if self.death:
            self.death("recorded")
        reply, extras = self._send(cid, action, args)
        if reply["type"] == "err" or not reply.get("ok"):
            ctx["pending_cmd"] = None
            self.r["state"] = self._base()
            resp = {}
            for k in reply:
                if k != "crc":
                    resp[k] = reply[k]
            self._event("error", {"command": cid, "response": resp})
            self._save()
            raise StepFailure(reply.get("code", "internal"), "%s rejected: %s: %s" % (cid, reply.get("code"), reply.get("msg", "")))
        return reply, extras

    def _query(self):
        cid = self._next_id()
        self._event("command", {"id": cid, "action": "state", "args": {}})
        self._save()
        reply, _ = self._send(cid, "state", {})
        if reply["type"] != "ack":
            raise StepFailure(reply.get("code", "internal"), "state rejected")
        res = reply.get("res", {})
        self._event("ack", {"id": cid, "ok": True, "t_ms": reply.get("t_ms", 0), "res": res})
        return res

    # ========================================================================================= close the unit
    def _events_from_reply(self, unit, label, ack, extras):
        ctx, cid = self.r["ctx"], ack["id"]
        cell = unit.get("cell")
        st = self._current_step()
        it = ctx["pos"]["iter"] if ctx["phase"] == "protocol" and st and st["type"] == "repeat" else None

        def base():
            b = {"command": cid, "step": label}
            if it is not None:
                b["iter"] = it
            return b
        evs = [("ack", {"id": cid, "ok": ack["ok"], "t_ms": ack.get("t_ms", 0), "res": ack.get("res", {})}, ack.get("cell"))]
        failure = None
        band = self.r["proto"].get("limits", {}).get("temperature_C")
        for m in extras:
            if m["type"] == "tel":
                b = base()
                b["data"], b["t_ms"], b["raw"] = m["data"], m["t_ms"], True
                evs.append(("reading", b, m.get("cell")))
                t = m["data"].get("temperature_C")
                if band and t is not None and not (band[0] <= t <= band[1]):
                    failure = StepFailure("limit", "temperature %s °C outside %s" % (t, band))
                if m["data"].get("ph_mV") is not None and it is not None and unit["type"] == "read":
                    ctx["rep"].setdefault("mv_initial", m["data"]["ph_mV"])
                    ctx["rep"]["mv_last"] = m["data"]["ph_mV"]
                if it is not None and unit["type"] == "read" and st.get("until") == "color_change":
                    num = m["data"].get("as7341_" + st["ratio"][0])
                    den = m["data"].get("as7341_" + st["ratio"][1])
                    if num is not None and den:
                        ctx["rep"].setdefault("r_initial", num / den)
                        ctx["rep"]["r_last"] = num / den
            else:
                b = base()
                b["event"], b["data"], b["t_ms"] = m["event"], m.get("data", {}), m["t_ms"]
                evs.append(("alert" if m["event"] in EVT_ALERT else "reading", b, m.get("cell")))
        if unit["type"] == "dose":
            res = ack.get("res", {})
            b = base()
            b["channel"], b["source"] = unit["channel"], unit.get("source")
            if "mass_g" in unit:
                b["requested_mass_g"], b["mass_g"] = unit["mass_g"], res.get("mass_g")
            if "volume_uL" in unit:
                b["requested_volume_uL"], b["volume_uL"] = unit["volume_uL"], res.get("volume_uL")
            evs.append(("dose", b, cell))
            tol = unit.get("tolerance_g")
            if tol is not None and res.get("mass_g") is not None and abs(res["mass_g"] - unit["mass_g"]) > tol:
                failure = StepFailure("limit", "dose of %s g outside %s ± %s g" % (res["mass_g"], unit["mass_g"], tol))
        return evs, failure

    def _close(self, ack, events, advance=True):
        ctx = self.r["ctx"]
        new, failure = None, None
        if advance:
            try:
                new = self._advance()
            except StepFailure as f:
                failure = f
        ctx["pending_cmd"] = None
        from_ = self._base() if self.r["state"] == "awaiting_ack" else self.r["state"]
        for type_, body, cell in events:
            self._event(type_, body, cell)
        self.r["state"] = new or self._base()
        if new:
            self._state_event(from_, new, ctx["reason"] if new == "aborted" else None)
        self._save()
        if failure:
            raise failure
