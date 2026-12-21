# standalone.py — the instrument on its own (STANDALONE.md): it runs its protocols and talks straight to the Core over HTTPS.
# Every Pico W device is standalone (NEXT.md step 7): tower, probes, fluorometer and power box (kind = cfg.DEV). They
# share this loop, the portal/claim, the journal and the HTTP client; what differs per kind are the duties
# (arl/duties.py: periodic probe readings, power box alerts and battery) and the protocols each one can run.
#
# Two modes:
#  setup   (no Wi-Fi or no token): open access point AutoReefLab-XXXX + the portal (portal.py); LED slow double blink.
#          When the portal has joined the home Wi-Fi and claimed the device, it switches to normal mode.
#  normal  one loop turn = one executor unit (or ~100 ms idle) + the housekeeping:
#          - keeps the home Wi-Fi (1 … 30 s backoff), NTP once a day (the Core's server_time when NTP fails);
#          - GET /api/device/config every poll_s (header X-Firmware): protocols, schedules and pending commands are
#            kept in config.json (written only when they change);
#          - commands: run_now → starts the run and acks {"ok": true, "run"} (waits while another run is active);
#            factory_reset → acks, clears and goes to setup; each ack is remembered (last 16) so a command whose ack
#            got lost is acked again, never run twice;
#          - schedules: a slot (next_at + k·every_h) that is due runs once, only with a valid time, even offline;
#          - duties (arl/duties.py) every turn; the config field `read_every_s` sets their interval;
#          - uploads the journal (≤ UPLOAD_BATCH events per POST) when idle, every UPLOAD_MS during a run;
#          - any 401 → clears the token (and the local data) and goes to setup mode;
#          - offline: everything keeps running locally; network calls back off 5 … 60 s.
#  The factory reset button (held RESET_HOLD_MS) works in normal mode, also in the middle of an action: it is watched
#  on every Core watch turn, the action stops (everything off) and the tower resets.
import arl
from arl import clock, duties, http_client, startup
from arl.executor import Executor
from arl.journal import Journal
from arl.portal import Portal, HttpServer
from arl.settings import Settings, ResetButton
from arl.timebase import TimeSync, parse_iso
from arl.transport import MemoryTransport
from arl.wifi import WiFi

LOOP_MS = 100
SETUP_LOOP_MS = 20
LINGER_MS = 3000                # after the success page, the portal stays up this long (the phone gets the page)
UPLOAD_MS = 30000
UPLOAD_BATCH = 100              # events per POST (≤ 500; small for the Pico RAM: the response lists every id)
UPLOAD_TURNS = 5                # batches per loop turn at most
HTTP_TIMEOUT_S = 5              # below the 8 s watchdog: every socket operation returns in time
BACKOFF_MIN_MS, BACKOFF_MAX_MS = 5000, 60000
HANDLED_MAX = 16


class Standalone:
    def __init__(self, cfg, hal, root=".", sta=None, ap=None, request=None, timesync=None, button_read=None,
                 reboot=None, portal_port=80, portal_host="0.0.0.0", default_core_url=None, unique_id=None):
        import network
        self.cfg, self.hal, self.root = cfg, hal, root
        self.sta = sta or network.WLAN(network.STA_IF)
        self.ap = ap or network.WLAN(network.AP_IF)
        self.request = request or http_client.request
        self.ts = timesync or TimeSync()
        self.reboot = reboot or _machine_reset
        self.portal_port, self.portal_host = portal_port, portal_host
        self.settings = Settings(root, unique_id=unique_id, kind=cfg.DEV)
        if default_core_url and not self.settings.data.get("core_url"):
            self.settings.data["core_url"] = default_core_url
        self.button = ResetButton(button_read, getattr(cfg, "RESET_HOLD_MS", 10000)) if button_read else None
        self.reset_requested = False
        self.tr = MemoryTransport()
        self.core = startup.assemble(cfg, hal, self.tr)
        if self.button is not None:
            self.core.watch_hook = self._watch_button     # the button is watched inside long actions too
        self.journal = Journal(_join(root, "journal"), self.settings.device_id, self.ts)
        self.ex = Executor(self.core, self.tr, self.journal, _join(root, "run.json"), now_ms=self.ts.now_ms)
        self.journal.record("alert", {"event": "restart", "data": {"boot": self.core.boot, "cause": self.core.cause}},
                            device=cfg.DEV)
        self.config = self.settings.load_config() or {}
        self.duties = duties.for_device(self)
        self.mode = None
        self.portal = self.server = self.wifi = None
        if self.settings.configured():
            self.enter_normal()
        else:
            self.enter_setup()

    # ================================================================================================== modes
    def enter_setup(self):
        self._close_portal()
        self.core.safety.all_off()
        if self.ex.active():
            self.ex.needs_recovery = True        # a run interrupted by setup resumes through the recovery rules
        self.mode = "setup"
        self.core.setup_mode, self.core.running = True, False
        self.portal = Portal(self.settings, self.sta, self.ap, self.cfg.MODEL,
                             default_core_url=self.settings.get("core_url"), request=self.request,
                             wait=self.core.wait, kind=self.cfg.DEV, sync_time=self._sync_time)
        self.portal.start()
        self.server = HttpServer(self.portal_port, self.portal_host).open()
        self.done_t = None

    def enter_normal(self):
        if self.mode == "setup" and self.ex.active():
            self.ex.needs_recovery = True
        self._close_portal()
        self.mode = "normal"
        self.core.setup_mode = False
        self.wifi = WiFi(self.settings.get("wifi_ssid"), self.settings.get("wifi_password"), wlan=self.sta)
        self.last_poll = self.last_upload = None
        self.backoff_t0, self.backoff_ms = None, 0
        self.config = self.settings.load_config() or {}

    def _sync_time(self):
        """before the claim: HTTPS checks the certificate dates against the clock (NTP sets the RTC on the Pico)"""
        if not self.ts.valid or self.ts.source != "ntp":
            self.ts.sync()

    def upload_now(self):
        """something urgent was recorded (a power box alert): upload on this turn, even inside the backoff"""
        self.last_upload = None
        self.backoff_t0, self.backoff_ms = None, 0

    def _close_portal(self):
        if self.server is not None:
            self.server.close()
            self.server = None
        if self.portal is not None:
            self.portal.stop()
            self.portal = None

    def close(self):
        self._close_portal()

    def factory_reset(self, source):
        self.settings.factory_reset()
        self._forget()
        self.reboot()                            # the Pico restarts here; on the PC the loop goes on in setup mode
        self.enter_setup()

    def unauthorized(self):
        """the Core no longer knows the token (device removed): back to setup, with nothing of the old owner"""
        self.settings.clear_token()
        self._forget()
        self.enter_setup()

    def _forget(self):
        self.journal.clear()
        self.ex.clear()
        self.config = {}
        self.settings.clear_config()             # the old owner's protocols and schedules must not run for the next
        self.settings.update(handled={}, schedule_done={})

    # =================================================================================================== loop
    def run(self):
        while True:
            self.step()

    def _watch_button(self):
        """held RESET_HOLD_MS in normal mode → factory reset; an action in progress stops at once (everything off)"""
        if self.mode != "normal" or self.reset_requested or not self.button.poll():
            return
        self.reset_requested = True
        if self.core.busy is not None:
            self.core.stop_requested = True      # the action ends with err interlock (stop) and switches all off

    def step(self):
        if self.mode == "setup":
            return self._setup_step()
        if self.button is not None:
            self._watch_button()
        if self.reset_requested:
            self.reset_requested = False
            return self.factory_reset("button")
        self.core.running = self.ex.active()
        if self.ex.active():
            self.ex.step()
            if self.reset_requested:
                return self.step()
            if not self.ex.active():             # the run just ended: upload and look for queued commands now
                self.last_poll = self.last_upload = None
        else:
            self.ex.idle(LOOP_MS)
        for d in self.duties:
            d.step()
        self._network()
        if self.mode == "normal":
            self._schedules()

    def _setup_step(self):
        self.server.poll(self.portal.handle)
        self.core.wait(SETUP_LOOP_MS)            # watchdog, leak watch, LED
        del self.tr.outputs[:]
        if self.portal.done:
            if self.done_t is None:
                self.done_t = clock.now()
            elif clock.since(self.done_t) >= LINGER_MS:
                self.enter_normal()

    # ================================================================================================ network
    def _network(self):
        if not self.wifi.keep():
            return
        if self.backoff_t0 is not None and clock.since(self.backoff_t0) < self.backoff_ms:
            return
        try:
            if self.ts.due():
                self.ts.sync()
            if self.last_poll is None or clock.since(self.last_poll) >= self.config.get("poll_s", 60) * 1000:
                self.poll()
            if self.mode == "normal" and self.journal.pending() and (
                    not self.ex.active() or self.last_upload is None or clock.since(self.last_upload) >= UPLOAD_MS):
                self.upload()
            self.backoff_t0, self.backoff_ms = None, 0
        except (OSError, ValueError):
            self.backoff_t0 = clock.now()
            self.backoff_ms = min(BACKOFF_MAX_MS, max(BACKOFF_MIN_MS, self.backoff_ms * 2))

    def _call(self, method, path, **kw):
        headers = {"Authorization": "Bearer %s" % self.settings.get("token"), "X-Firmware": arl.FIRMWARE}
        if "json_body" not in kw and "body" in kw:
            headers["Content-Type"] = "application/json"
        return self.request(method, self.settings.get("core_url").rstrip("/") + path, headers=headers,
                            timeout_s=HTTP_TIMEOUT_S, retries=1, backoff_ms=1000, sleep=self.core.wait, **kw)

    def poll(self):
        self.last_poll = clock.now()
        r = self._call("GET", "/api/device/config")
        if r.status == 401:
            return self.unauthorized()
        if r.status != 200:
            return
        data = r.json() or {}
        st = data.get("server_time")
        if st and (not self.ts.valid or self.ts.source != "ntp"):
            try:
                self.ts.set_ms(parse_iso(st), "core")
            except ValueError:
                pass
        keep = {"poll_s": data.get("poll_s") or 60, "protocols": data.get("protocols") or [],
                "schedules": data.get("schedules") or []}
        if data.get("read_every_s"):
            keep["read_every_s"] = data["read_every_s"]
        if keep != self.config:
            self.config = keep
            self.settings.save_config(keep)
        self._commands(data.get("commands") or [])

    def upload(self):
        for _ in range(UPLOAD_TURNS):
            st = self.journal.upload(lambda body, length: self._call("POST", "/api/device/events", body=body,
                                                                       length=length), batch=UPLOAD_BATCH)
            self.last_upload = clock.now()
            if st == 401:
                return self.unauthorized()
            if st != 200 or not self.journal.pending():
                return

    # =============================================================================================== commands
    def _protocol(self, name, version=None):
        best = None
        for p in self.config.get("protocols", []):
            if p.get("protocol") == name and (version is None or p.get("version") == version):
                if best is None or p.get("version", 0) > best.get("version", 0):
                    best = p
        return best

    def _ack(self, cid, body):
        """→ False when the device went back to setup (401)"""
        try:
            r = self._call("POST", "/api/device/commands/%s/ack" % cid, json_body=body)
        except OSError:
            return True                          # acked again on the next poll
        if r.status == 401:
            self.unauthorized()
            return False
        return True

    def _remember(self, cid, body):
        handled = self.settings.get("handled") or {}
        handled[cid] = body
        while len(handled) > HANDLED_MAX:
            del handled[sorted(handled, key=_num)[0]]
        self.settings.update(handled=handled)

    def _commands(self, cmds):
        for c in cmds:
            if self.mode != "normal":
                return
            cid = str(c.get("id"))
            handled = self.settings.get("handled") or {}
            if cid in handled:
                self._ack(cid, handled[cid])
                continue
            action = c.get("action")
            if action == "factory_reset":
                self._remember(cid, {"ok": True})
                if self._ack(cid, {"ok": True}):
                    self.factory_reset("command")
                return
            if action == "run_now":
                if self.ex.started_by(cid):          # started, then a power cut came before the ack was remembered
                    body = {"ok": True, "run": self.ex.run_id()}
                    self._remember(cid, body)
                    if not self._ack(cid, body):
                        return
                    continue
                if not self.ts.valid or self.ex.active():
                    continue                     # stays pending at the Core; handled on a later poll
                proto = self._protocol(c.get("protocol"), c.get("version"))
                if proto is None:
                    body = {"ok": False, "error": "unknown protocol %s@%s" % (c.get("protocol"), c.get("version"))}
                else:
                    try:
                        body = {"ok": True, "run": self.ex.start(proto, command=cid)}
                    except ValueError as e:
                        body = {"ok": False, "error": str(e)[:200]}
            else:
                body = {"ok": False, "error": "unknown action %s" % action}
            self._remember(cid, body)
            if not self._ack(cid, body):
                return

    # ============================================================================================== schedules
    def _schedules(self):
        if self.ex.active() or not self.ts.valid:
            return
        now = self.ts.now_ms()
        done = self.settings.get("schedule_done") or {}
        for s in self.config.get("schedules", []):
            try:
                nxt = parse_iso(s["next_at"])
                every = int(float(s.get("every_h") or 0) * 3600000)
            except (KeyError, ValueError, TypeError):
                continue
            if nxt > now:
                continue
            slot = nxt + (now - nxt) // every * every if every > 0 else nxt
            sid = str(s.get("id"))
            if done.get(sid, -1) >= slot:
                continue
            done[sid] = slot
            self.settings.update(schedule_done=done)
            proto = self._protocol(s.get("protocol"), s.get("version"))
            try:
                if proto is None:
                    raise ValueError("protocol %s@%s is not in the config" % (s.get("protocol"), s.get("version")))
                self.ex.start(proto)
                return
            except ValueError as e:
                self.journal.record("error", {"reason": "scheduled run did not start", "schedule": s.get("id"),
                                              "error": str(e)[:200]}, device=self.cfg.DEV)


def _num(k):
    try:
        return int(k)
    except ValueError:
        return 0


def _join(root, name):
    return name if root in ("", ".") else root + "/" + name


def _machine_reset():
    import machine
    machine.reset()
