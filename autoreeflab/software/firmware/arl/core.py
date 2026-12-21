# core.py — the common core of the instruments: contract 2.0 protocol line by line, id memory, watchers.
#
# One JSON line per message, in memory: the protocol executor (arl/executor.py) in the same program is the sender.
# Receives: `cmd`. Sends: `hello` and `cap` on connect (and
# `evt restart` on the 1st connection after power-up), `tel`/`evt`/`ack` or `err` for each command, and the watchers' `evt`.
#
# Rules (contract/README.md):
#  - CRC-32 of the canonical JSON without `crc` (jsonc.py); a line with a wrong CRC → `err crc` WITHOUT id (the sender resends);
#  - one command at a time. Another one arriving during an action: `err busy` (with the id); `state` answers right away;
#    `stop` stops the running action;
#  - memory of the last 16 ids with the whole reply (tel/evt/ack or err). The same id again returns the same reply
#    without repeating the action. `state` and line errors (crc, format, busy, unknown action) are not stored;
#  - new `boot` on every restart: the executor knows the id memory was lost;
#  - a hang of the program (executor included) is caught by the hardware watchdog (WDT_MS).
import arl
from arl import jsonc, clock, status_led
from arl.safety import Safety, Interlock, CommandError
from arl.hal import NotAvailable

ID_MEMORY = 16
CONNECTED, LINE, TOO_LONG = "connected", "line", "too_long"
_ID_OK = "abcdefghijklmnopqrstuvwxyz0123456789-"


def valid_id(cid):
    if not isinstance(cid, str) or not cid.startswith("c-") or not 6 <= len(cid) <= 62:
        return False
    for ch in cid[2:]:
        if ch not in _ID_OK:
            return False
    return True


def r4(x):
    return round(x, 4)


class Core:
    def __init__(self, cfg, hal, transport, actions_cls):
        self.cfg, self.hal, self.tr = cfg, hal, transport
        self.safety = Safety(cfg, hal)
        self.uptime = clock.Uptime()
        hal.start()
        hal.watchdog_start(cfg.WDT_MS)
        self.boot = "boot-" + jsonc.hex8(hal.random32() & 0xFFFFFFFF)
        self.cause = hal.reset_cause()
        self.seq = 0
        self.memory = []            # [[id, [(type, fields), …]], …] oldest to newest
        self.busy = None            # id of the running command
        self.stop_requested = False
        self.replies = None         # replies of the running command (tel/evt before the ack)
        self.restart_announced = False
        self.leak_before = False
        self.running = False            # standalone: a protocol run is active (LED "working" between commands)
        self.setup_mode = False         # standalone: setup portal open (LED slow double blink)
        self.watch_hook = None          # standalone: called on every watch turn, also inside actions (reset button)
        self.actions = actions_cls(self)

    # ================================================================== output
    def send(self, mtype, fields):
        self.seq = (self.seq + 1) & 0xFFFFFFFF
        m = {"v": arl.CONTRACT, "dev": self.cfg.DEV, "seq": self.seq, "type": mtype}
        for k in fields:
            m[k] = fields[k]
        self.tr.send(jsonc.sign(m))

    def emit(self, mtype, fields):
        """tel/evt from inside an action: goes along with the command reply (and stays in the id memory)"""
        if self.replies is not None:
            self.replies.append((mtype, fields))
        else:
            self.send(mtype, fields)

    def t_ms(self):
        return self.uptime()

    def _err(self, cid, code, msg):
        c = {"code": code, "msg": str(msg)[:200]}
        if cid is not None:
            c["id"] = cid
        self.send("err", c)

    # ================================================================== loop
    def run(self):
        while True:
            self.step()
            clock.sleep(self.cfg.PERIOD_MS)

    def step(self):
        """one turn of the idle loop: serves the network and watches"""
        try:
            self._serve()
            self._watch()
        except Interlock:
            pass            # idle there is no command to answer; the watchers already sent the evt

    def wait(self, ms):
        """waits INSIDE an action, without stopping watching or serving the network. Raises Interlock."""
        t0 = clock.now()
        while True:
            self._serve()
            self._watch()
            if self.stop_requested:
                raise Interlock("stop", "stopped by a stop command")
            r = ms - clock.since(t0)
            if r <= 0:
                return
            clock.sleep(r if r < self.cfg.PERIOD_MS else self.cfg.PERIOD_MS)

    def _serve(self):
        self.hal.watchdog_feed()
        self.uptime()
        while True:
            ev = self.tr.next()
            if ev is None:
                return
            if ev[0] == CONNECTED:
                self._connected()
            elif ev[0] == TOO_LONG:
                self._err(None, "format", "line too long")
            else:
                self._line(ev[1])

    def _watch(self):
        leak = self.hal.leak()
        if leak != self.leak_before:
            self.leak_before = leak
            if leak:
                self.safety.all_off()
            self.send("evt", {"t_ms": self.t_ms(), "event": "leak", "data": {"loop": "open" if leak else "closed"}})
            if leak:
                self.send("evt", {"t_ms": self.t_ms(), "event": "safe_state", "data": {"reason": "leak"}})
        if leak and self.busy is not None:
            raise Interlock("leak", "leak loop open")
        self.safety.check()
        if self.watch_hook is not None:
            self.watch_hook()
        self.hal.status_led(status_led.pattern(self.leak_before, self.busy is not None or self.running,
                                               self.t_ms(), self.setup_mode))   # D5

    # ================================================================== input
    def _connected(self):
        self.seq = 0                       # seq is per connection (contract)
        cfg = self.cfg
        self.send("hello", {"model": cfg.MODEL, "serial": self.hal.serial(), "firmware": arl.FIRMWARE,
                            "contract": arl.CONTRACT})
        self.send("cap", self.capabilities())
        if not self.restart_announced:
            self.restart_announced = True
            self.send("evt", {"t_ms": self.t_ms(), "event": "restart", "data": {"boot": self.boot, "cause": self.cause}})

    def capabilities(self):
        cfg = self.cfg
        actions = [a for a in cfg.ACTIONS if a != "rotate" or self.hal.has_rotation]
        names = {"ph": "ph_mV", "temperature": "temperature_C", "mass": "mass_g", "ec": "ec_mS", "orp": "orp_mV"}
        reads = []
        for c in cfg.READ_CHANNELS:
            if c == "as7341":
                reads += ["as7341_" + f for f in ("f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "clear", "nir")]
            elif c in getattr(cfg, "METHODS", {}):
                reads += [c + s for s in ("_V", "_dark_V", "_signal_V")]
            else:
                reads.append(names.get(c, c))
        cap = {"actions": actions, "read_channels": reads,
               "limits": {"id_memory": ID_MEMORY,
                          "pumps_per_cell": cfg.PUMPS_PER_CELL}}
        if cfg.CELLS:
            cap["cells"] = list(cfg.CELLS)
        if cfg.CHANNELS:
            cap["channels"] = sorted(cfg.CHANNELS)
        for name, attr in (("max_mass_g", "MAX_MASS_G"), ("drawers", "N_DRAWERS"), ("max_volume_uL", "MAX_VOLUME_UL")):
            if hasattr(cfg, attr):
                cap["limits"][name] = getattr(cfg, attr)
        return cap

    def _line(self, line):
        try:
            m, can = jsonc.parse(line)
        except jsonc.JSONError as e:
            return self._err(None, "format", "JSON: %s" % e)
        if not isinstance(m, dict):
            return self._err(None, "format", "the message is not an object")
        if m.get("crc") != jsonc.crc_text(can):
            return self._err(None, "crc", "crc mismatch")
        if m.get("v") not in arl.ACCEPTED_CONTRACTS:
            return self._err(None, "format", "contract version %s" % m.get("v"))
        if m.get("dev") != self.cfg.DEV:
            return self._err(None, "format", "message for %s, this is %s" % (m.get("dev"), self.cfg.DEV))
        mtype = m.get("type")
        if mtype != "cmd":
            return self._err(None, "format", "type %s is not a command" % mtype)
        self._cmd(m)

    # ================================================================== commands
    def _remember(self, cid, resp):
        self.memory.append([cid, resp])
        while len(self.memory) > ID_MEMORY:
            self.memory.pop(0)

    def _remembered(self, cid):
        for i, r in self.memory:
            if i == cid:
                return r
        return None

    def last_ids(self):
        return [i for i, _ in self.memory]

    def state(self):
        return {"boot": self.boot, "firmware": arl.FIRMWARE, "contract": arl.CONTRACT, "last_ids": self.last_ids(),
                "busy": self.busy is not None, "safe": self.leak_before}

    def _cmd(self, m):
        cid, action, args = m.get("id"), m.get("action"), m.get("args", {})
        if not valid_id(cid):
            return self._err(None, "format", "command id does not match the pattern")
        if not isinstance(args, dict):
            return self._err(cid, "format", "args is not an object")
        if action == "state":                        # query: not stored, answers even when busy
            return self.send("ack", {"id": cid, "ok": True, "t_ms": 0, "action": "state", "res": self.state()})
        remembered = self._remembered(cid)
        if remembered is not None:                   # same id: repeats the reply, does NOT repeat the action
            for mtype, fields in remembered:
                self.send(mtype, fields)
            return
        if self.busy is not None:
            if action == "stop":
                self.stop_requested = True
                self._remember(cid, [("ack", {"id": cid, "ok": True, "t_ms": 0, "action": "stop", "res": {"stopped": self.busy}})])
                return self.send("ack", {"id": cid, "ok": True, "t_ms": 0, "action": "stop", "res": {"stopped": self.busy}})
            return self._err(cid, "busy", "running %s" % self.busy)
        if action not in self.cfg.ACTIONS or (action == "rotate" and not self.hal.has_rotation):
            return self._err(cid, "unknown_action", "%s does not exist on %s" % (action, self.cfg.DEV))
        self._execute(cid, action, args)

    def _execute(self, cid, action, args):
        self.busy, self.stop_requested, self.replies = cid, False, []
        t0 = clock.now()
        try:
            r = getattr(self.actions, action)(args)
            res, cell = r if isinstance(r, tuple) else (r, None)
            ack = {"id": cid, "ok": True, "t_ms": clock.since(t0), "action": action, "res": res or {}}
            if cell is not None:
                ack["cell"] = cell
            self.replies.append(("ack", ack))
        except Interlock as e:
            self.safety.all_off()
            self.replies.append(("err", {"id": cid, "code": "interlock", "msg": ("%s: %s" % (e.reason, e.msg))[:200]}))
        except CommandError as e:
            self.safety.all_off()
            self.replies.append(("err", {"id": cid, "code": e.code, "msg": e.msg[:200]}))
        except NotAvailable as e:
            self.safety.all_off()
            self.replies.append(("err", {"id": cid, "code": "unknown_action", "msg": ("no %s" % e)[:200]}))
        except OSError as e:
            self.safety.all_off()
            self.replies.append(("err", {"id": cid, "code": "sensor", "msg": ("%s" % e)[:200]}))
        except Exception as e:  # program error: safety first
            self.safety.all_off()
            self.replies.append(("err", {"id": cid, "code": "internal", "msg": ("%s: %s" % (type(e).__name__, e))[:200]}))
        resp, self.replies = self.replies, None
        self.busy, self.stop_requested = None, False
        self._remember(cid, resp)
        for mtype, fields in resp:
            self.send(mtype, fields)
