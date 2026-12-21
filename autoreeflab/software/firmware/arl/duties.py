# duties.py — the periodic work of a standalone device besides its protocol runs (NEXT.md step 7). Standalone calls
# step() of each duty on every normal-mode loop turn (~100 ms idle); what they produce goes to the event journal and
# is uploaded with everything else (POST /api/device/events, contract 2.1).
#  PeriodicReadings  (probes) every `read_every_s` (Core config; default cfg.READ_EVERY_S; at least
#                    MIN_READ_EVERY_S) one `read` of all READ_CHANNELS through the contract command path (same Core,
#                    interlocks and id memory as a protocol step) → `reading` event, run null:
#                    {"source": "periodic", "data": {"ph_mV", "orp_mV", "temperature_C"}, "t_ms", "raw": true};
#                    a failed reading → `error` event {"reason": "periodic reading failed", "response": {code, msg}}.
#                    Skipped while a protocol run is active (the run reads the probes itself).
#  PowerBoxAlerts    (power box) the Alerter (alerts.py) on the signal pins and the DRS battery: each alert →
#                    `alert` event {"event": signal, "active", "seq"}; each battery reading (every `read_every_s`,
#                    default BATTERY_MS) → `reading` event {"source": "battery", "data": {vbat_V…}, "faults"}. A new
#                    alert asks for an upload at once (even inside the network backoff).
from arl import clock
from arl.alerts import Alerter

MIN_READ_EVERY_S = 10
BATTERY_KEYS = ("vbat_V", "ibat_A", "tbat_C", "vout_V", "iout_A")


def for_device(app):
    """the duties of this device kind (from its config)"""
    out = []
    if getattr(app.cfg, "READ_EVERY_S", None):
        out.append(PeriodicReadings(app))
    if getattr(app.cfg, "SIGNALS", None):
        out.append(PowerBoxAlerts(app))
    return out


def _every_s(app, default_s):
    try:
        s = float(app.config.get("read_every_s") or default_s)
    except (TypeError, ValueError):
        s = default_s
    return max(MIN_READ_EVERY_S, s)


class PeriodicReadings:
    def __init__(self, app):
        self.app = app
        self.last = None
        self.n = 0

    def step(self):
        app = self.app
        if app.ex.active():
            return
        if self.last is not None and clock.since(self.last) < _every_s(app, app.cfg.READ_EVERY_S) * 1000:
            return
        self.last = clock.now()
        self.n += 1
        dev = app.cfg.DEV
        try:
            reply, extras = app.ex.command("c-periodic-%d" % self.n, "read", {"channels": list(app.cfg.READ_CHANNELS)})
        except Exception as e:                       # no reply at all (StepFailure timeout)
            app.journal.record("error", {"reason": "periodic reading failed", "response": {"msg": str(e)[:200]}},
                               device=dev)
            return
        if reply["type"] == "err" or not reply.get("ok"):
            app.journal.record("error", {"reason": "periodic reading failed",
                                         "response": {"code": reply.get("code"), "msg": reply.get("msg", "")}},
                               device=dev)
            return
        for m in extras:
            if m["type"] == "tel":
                app.journal.record("reading", {"source": "periodic", "data": m["data"], "t_ms": m["t_ms"], "raw": True},
                                   device=dev)


class PowerBoxAlerts:
    def __init__(self, app):
        self.app = app
        self.alerter = Alerter(app.cfg, read=app.hal.signal, deliver=self._record, battery=app.hal.battery)

    def step(self):
        self.alerter.battery_ms = int(_every_s(self.app, self.app.cfg.BATTERY_MS / 1000) * 1000)
        self.alerter.step()

    def _record(self, alerts, battery=None):
        j, dev = self.app.journal, self.app.cfg.DEV
        for a in alerts:
            j.record("alert", {"event": a["signal"], "active": a["active"], "seq": a["seq"]}, device=dev)
        if battery:
            body = {"source": "battery", "data": {}}
            for k in BATTERY_KEYS:
                if k in battery:
                    body["data"][k] = battery[k]
            if "faults" in battery:
                body["faults"] = battery["faults"]
            j.record("reading", body, device=dev)
        if alerts:
            self.app.upload_now()
        return True
