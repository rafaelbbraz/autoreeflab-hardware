# alerts.py — logic of the power box alerts Pico W (T209). No network and no pins in here: everything that talks to
# the world comes in as functions (read, now, to_cloud), so the same code runs on the Pico and in the PC tests with a
# fake clock.
#
# What it does:
#  1. reads the signals (mains failure, battery low, relay cut, leak, supply stopped) and only accepts a change after
#     STEADY equal readings in a row;
#  2. each change becomes an alert {signal, active, seq} in the queue; the queue goes to the CLOUD (the Core warns the
#     phone) right away, over the home Wi-Fi, and again every RESEND_MS until the cloud accepts it;
#  3. the alert that returns to normal is sent too (the cloud knows it is over);
#  4. (T218) every BATTERY_MS it reads the DRS over Modbus (battery(), optional) and sends the reading to the cloud in
#     the same message as the alerts; the Core computes the charge and the time left. A reading that did not arrive
#     blocks nothing.
# The buzzer and the door lights do NOT depend on this: they are hard-wired (T208).
from arl import clock as _clock


class Alerter:
    def __init__(self, cfg, read, to_cloud, now=None, since=None, battery=None):
        self.cfg = cfg
        self.read = read                    # read(pin) -> 0/1
        self.to_cloud = to_cloud            # to_cloud(list of alerts[, battery]) -> True if the cloud accepted
        self.now = now or _clock.now
        self.since = since or (lambda t: _clock.since(t))
        self.state = {n: False for n in cfg.SIGNALS}            # accepted alarm (after debouncing)
        self.candidate = {n: (False, 0) for n in cfg.SIGNALS}   # (value, how many readings in a row)
        self.queue = []                                         # alerts not accepted yet
        self.seq = 0
        self.last_send = None
        self.battery = battery              # battery() -> DRS dict (drs_modbus.DRS.read) or None
        self.last_battery = None
        self.reading = None                 # last battery reading not yet delivered

    def _alarm(self, name):
        pin, level = self.cfg.SIGNALS[name]
        return self.read(pin) == level

    def read_signals(self):
        """one reading of the pins; returns the list of signals whose accepted state changed this turn"""
        changed = []
        for n in self.cfg.SIGNALS:
            v = self._alarm(n)
            c, k = self.candidate[n]
            k = k + 1 if v == c else 1
            self.candidate[n] = (v, k)
            if k >= self.cfg.STEADY and v != self.state[n]:
                self.state[n] = v
                self.seq += 1
                self.queue.append({"signal": n, "active": v, "seq": self.seq})
                changed.append(n)
        return changed

    def read_battery(self):
        if self.battery is None:
            return
        if self.last_battery is not None and self.since(self.last_battery) < self.cfg.BATTERY_MS:
            return
        self.last_battery = self.now()
        try:
            d = self.battery()
        except Exception:
            d = None
        if d:
            self.reading = d                # the newest replaces the one not delivered

    def _send(self):
        if self.reading is None:
            ok = self.to_cloud(list(self.queue))
        else:
            ok = self.to_cloud(list(self.queue), self.reading)
        if ok:
            self.queue, self.reading = [], None
        return ok

    def step(self):
        """call every READ_MS"""
        if self.read_signals():
            self.last_send = None           # a new alert goes out right away, even if the battery just went
        self.read_battery()
        if (self.queue or self.reading is not None) and (self.last_send is None or self.since(self.last_send) >= self.cfg.RESEND_MS):
            self.last_send = self.now()     # a cloud that is down does not become a connection every turn
            self._send()
