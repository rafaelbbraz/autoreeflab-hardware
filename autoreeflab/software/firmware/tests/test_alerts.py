# test_alerts.py — T209: the power box alerts Pico (arl/alerts.py) with fake pins, cloud and clock.
from arl.alerts import Alerter
from arl.alerts_config import Alerts


class World:
    def __init__(self):
        self.t = 0
        self.pins = {2: 0, 3: 0, 4: 0, 5: 1, 6: 0}            # all normal (see alerts_config.py)
        self.cloud_ok = True
        self.on_cloud, self.attempts = [], 0

    def al(self):
        return Alerter(Alerts, read=lambda p: self.pins[p], to_cloud=self._cloud, now=lambda: self.t, since=lambda t0: self.t - t0)

    def _cloud(self, als):
        self.attempts += 1
        if self.cloud_ok:
            self.on_cloud.extend(als)
        return self.cloud_ok

    def run(self, a, ms):
        for _ in range(ms // Alerts.READ_MS):
            self.t += Alerts.READ_MS
            a.step()


def test_the_alerter_talks_only_to_the_cloud():
    assert not hasattr(Alerts, "SCREEN_SILENT_MS") and not hasattr(Alerts, "BACK_TO_LAB_MS")
    a = World().al()
    assert not hasattr(a, "to_screen") and not hasattr(a, "network")


def test_nothing_happens_with_everything_normal():
    w = World(); a = w.al(); w.run(a, 10000)
    assert w.on_cloud == [] and w.attempts == 0


def test_leak_is_an_alarm_at_zero_and_the_others_at_one():
    w = World(); a = w.al()
    w.pins[5] = 0; w.pins[2] = 1
    w.run(a, 1000)
    assert {(x["signal"], x["active"]) for x in w.on_cloud} == {("leak", True), ("mains_failure", True)}


def test_short_bounce_does_not_become_an_alert():
    w = World(); a = w.al()
    for _ in range(5):                                   # 1 reading in alarm, 1 normal, ... (never 3 in a row)
        w.pins[5] = 0; w.run(a, 100)
        w.pins[5] = 1; w.run(a, 100)
    assert w.on_cloud == []


def test_return_to_normal_is_also_reported_in_order():
    w = World(); a = w.al()
    w.pins[4] = 1; w.run(a, 1000)
    w.pins[4] = 0; w.run(a, 6000)
    assert [(x["signal"], x["active"]) for x in w.on_cloud] == [("relay_cut", True), ("relay_cut", False)]
    assert [x["seq"] for x in w.on_cloud] == [1, 2]


def test_a_new_alert_goes_out_right_away():
    w = World(); a = w.al()
    w.pins[5] = 0; w.run(a, 300)                          # STEADY readings: accepted on the 3rd
    assert [(x["signal"], x["active"]) for x in w.on_cloud] == [("leak", True)]


def test_cloud_down_keeps_trying_every_resend_ms_until_it_accepts():
    w = World(); a = w.al(); w.cloud_ok = False
    w.pins[5] = 0
    w.run(a, 60000)
    assert w.on_cloud == [] and w.attempts <= 60000 // Alerts.RESEND_MS + 1
    w.cloud_ok = True; w.run(a, Alerts.RESEND_MS)
    assert [(x["signal"], x["active"]) for x in w.on_cloud] == [("leak", True)]


def test_alert_already_over_is_still_delivered_while_unconfirmed():
    w = World(); a = w.al(); w.cloud_ok = False
    w.pins[3] = 1; w.run(a, 1000)
    w.pins[3] = 0; w.run(a, 1000)
    w.cloud_ok = True; w.run(a, Alerts.RESEND_MS)
    assert [(x["signal"], x["active"]) for x in w.on_cloud] == [("battery_low", True), ("battery_low", False)]


# ---- T210: the real network functions (arl/alerts_net.py) ----
import json as _json
from arl import alerts_net as R


class _Resp:
    def __init__(self, c): self.status_code = c
    def close(self): pass


def test_cloud_accepts_only_2xx_and_sends_the_token():
    seen = []
    def post(url, data=None, headers=None):
        seen.append((url, _json.loads(data), headers["Authorization"])); return _Resp(201)
    assert R.to_cloud("https://core.example/api/alerts", "abc", "alerts", post=post)([{"signal": "mains_failure", "active": True, "seq": 3}])
    assert seen[0][2] == "Bearer abc" and seen[0][1]["items"][0]["signal"] == "mains_failure"
    assert not R.to_cloud("u", "t", "alerts", post=lambda *a, **k: _Resp(503))([])
    def fails(*a, **k): raise OSError("no network")
    assert not R.to_cloud("u", "t", "alerts", post=fails)([])


def test_cloud_message_carries_the_battery():
    """the cloud is the only receiver: one message with boot, items and the battery reading"""
    seen = []
    def post(url, data=None, headers=None):
        seen.append(_json.loads(data)); return _Resp(200)
    send = R.to_cloud("https://core.example/api/alerts", "abc", "alerts", post=post)
    assert send([{"signal": "leak", "active": True, "seq": 1}], {"vbat_V": 26.1})
    assert seen[0] == {"type": "alerts", "dev": "alerts", "boot": R.BOOT, "items": [{"signal": "leak", "active": True, "seq": 1}],
                       "battery": {"vbat_V": 26.1}}
    assert len(R.BOOT) == 8 and not hasattr(R, "to_screen")


class _Wlan:
    def __init__(self, connects): self.connects, self.ssid, self.ok = connects, None, False
    def disconnect(self): self.ok = False
    def connect(self, ssid, password): self.ssid = ssid; self.ok = self.connects
    def isconnected(self): return self.ok


def test_home_wifi_connect_and_timeout():
    t = [0]
    def sleep(ms): t[0] += ms
    w = _Wlan(True)
    assert R.connect_wifi(w, "home", "b", lambda: t[0], lambda t0: t[0] - t0, sleep) and w.ssid == "home"
    w2 = _Wlan(False)
    t0 = t[0]; assert not R.connect_wifi(w2, "home", "b", lambda: t[0], lambda t0: t[0] - t0, sleep) and t[0] - t0 >= R.CONNECT_MS
    assert not hasattr(R, "switch_network")


# ---- T218: battery (DRS Modbus) together with the alerts ----------------------------------------------------------
class BatteryWorld(World):
    def __init__(self):
        super().__init__(); self.reads = 0; self.batteries = []; self.drs_ok = True

    def al(self):
        return Alerter(Alerts, read=lambda p: self.pins[p], to_cloud=self._cloud2, now=lambda: self.t,
                       since=lambda t0: self.t - t0, battery=self._drs)

    def _drs(self):
        self.reads += 1
        if not self.drs_ok:
            raise OSError("no answer")
        return {"vbat_V": 26.5, "iout_A": 2.9, "faults": []}

    def _cloud2(self, als, battery=None):
        self.attempts += 1
        if self.cloud_ok:
            self.on_cloud.extend(als)
            if battery:
                self.batteries.append(battery)
        return self.cloud_ok


def test_battery_goes_to_the_cloud_every_minute():
    w = BatteryWorld(); a = w.al(); w.run(a, 180000)
    assert w.reads == 3 and len(w.batteries) == 3 and w.on_cloud == []


def test_cloud_down_battery_does_not_become_a_connection_every_turn():
    w = BatteryWorld(); w.cloud_ok = False; a = w.al()
    w.run(a, 120000)
    assert w.attempts <= 120000 // Alerts.RESEND_MS + 1
    w.cloud_ok = True; w.run(a, 10000)
    assert len(w.batteries) == 1                           # the newest, once


def test_silent_drs_does_not_disturb_the_alerts():
    w = BatteryWorld(); w.drs_ok = False; a = w.al()
    w.pins[5] = 0; w.run(a, 1000)
    assert [(x["signal"], x["active"]) for x in w.on_cloud] == [("leak", True)] and w.batteries == []


def test_alarm_and_battery_in_the_same_message():
    w = BatteryWorld(); a = w.al()
    w.pins[2] = 1; w.run(a, 500)
    assert w.on_cloud[0]["signal"] == "mains_failure" and len(w.batteries) == 1


def test_supply_stopped_is_an_alarm_when_the_drdn_contact_opens():
    w = World(); a = w.al()
    w.pins[6] = 1; w.run(a, 1000)
    assert [(x["signal"], x["active"]) for x in w.on_cloud] == [("supply_stopped", True)]
