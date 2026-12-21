# alerts.py — logic of the power box alerts (T209). No network and no pins in here: everything that talks to the
# world comes in as functions (read, deliver, battery, now), so the same code runs on the Pico and in the PC tests
# with a fake clock. The standalone power box (arl/duties.py, PowerBoxAlerts) delivers to its event journal, which
# uploads to the Core API (POST /api/device/events) like every standalone device.
#
# What it does:
#  1. reads the signals (mains failure, battery low, relay cut, leak, supply stopped) and only accepts a change after
#     STEADY equal readings in a row;
#  2. each change becomes an alert {signal, active, seq} in the queue; the queue is delivered right away, and again
#     every RESEND_MS until deliver() accepts it;
#  3. the alert that returns to normal is delivered too (the Core knows it is over);
#  4. (T218) every battery_ms (BATTERY_MS, or the Core config) it reads the DRS over Modbus (battery(), optional) and
#     delivers the reading with the alerts; the Core computes the charge and the time left. A reading that did not
#     arrive blocks nothing.
# The buzzer and the door lights do NOT depend on this: they are hard-wired (T208).
from arl import clock as _clock


class Alerter:
    def __init__(self, cfg, read, deliver, now=None, since=None, battery=None):
        self.cfg = cfg
        self.read = read                    # read(pin) -> 0/1
        self.deliver = deliver              # deliver(list of alerts[, battery]) -> True if accepted
        self.now = now or _clock.now
        self.since = since or (lambda t: _clock.since(t))
        self.state = {n: False for n in cfg.SIGNALS}            # accepted alarm (after debouncing)
        self.candidate = {n: (False, 0) for n in cfg.SIGNALS}   # (value, how many readings in a row)
        self.queue = []                                         # alerts not accepted yet
        self.seq = 0
        self.last_send = None
        self.battery = battery              # battery() -> DRS dict (drs_modbus.DRS.read) or None
        self.battery_ms = cfg.BATTERY_MS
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
        if self.last_battery is not None and self.since(self.last_battery) < self.battery_ms:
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
            ok = self.deliver(list(self.queue))
        else:
            ok = self.deliver(list(self.queue), self.reading)
        if ok:
            self.queue, self.reading = [], None
        return ok

    def step(self):
        """call every loop turn (~100 ms)"""
        if self.read_signals():
            self.last_send = None           # a new alert goes out right away, even if the battery just went
        self.read_battery()
        if (self.queue or self.reading is not None) and (self.last_send is None or self.since(self.last_send) >= self.cfg.RESEND_MS):
            self.last_send = self.now()     # a receiver that refuses is not retried every turn
            self._send()
