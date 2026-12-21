# alerts_net.py — T210: the network functions the Alerter (arl/alerts.py) receives, for the real Pico W.
#  - to_cloud(alerts, battery=None): HTTPS POST to CLOUD_URL with the device token, body
#    {"type":"alerts","dev":..,"boot":..,"items":[{signal, active, seq}..],"battery":{..}}; accepted = HTTP 2xx;
#  - connect_wifi(...): joins the home Wi-Fi (waits up to CONNECT_MS).
# Everything with a short timeout: the Alerter loop must not hang (the watchdog resets the Pico after WDT_MS).
import json

CONNECT_MS = 10000

try:
    import os as _os
    BOOT = "".join("%02x" % b for b in _os.urandom(4))     # drawn at every start: the Core knows when seq restarts
except Exception:
    import random as _r
    BOOT = "%08x" % _r.getrandbits(32)


def message(dev, alerts, battery=None):
    m = {"type": "alerts", "dev": dev, "boot": BOOT, "items": alerts}
    if battery:
        m["battery"] = battery              # T218: DRS reading (drs_modbus.DRS.read)
    return (json.dumps(m) + "\n").encode()


def to_cloud(url, token, dev, post=None):
    if post is None:
        try:
            import requests as _r
        except ImportError:
            import urequests as _r
        post = _r.post

    def send(alerts, battery=None):
        try:
            r = post(url, data=message(dev, alerts, battery), headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
            ok = 200 <= r.status_code < 300
            try:
                r.close()
            except Exception:
                pass
            return ok
        except Exception:
            return False
    return send


def connect_wifi(wlan, ssid, password, now, since, sleep):
    """(re)joins the home Wi-Fi; True when connected within CONNECT_MS"""
    try:
        wlan.disconnect()
    except Exception:
        pass
    wlan.connect(ssid, password)
    t0 = now()
    while not wlan.isconnected() and since(t0) < CONNECT_MS:
        sleep(100)
    return wlan.isconnected()
