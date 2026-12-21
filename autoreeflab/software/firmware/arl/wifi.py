# wifi.py — Pico W home Wi-Fi (MicroPython `network`) with reconnection: 1, 2, 4 … 30 s between attempts.
# Standalone mode only needs the station interface to reach the Core over HTTPS (no server listens on the home network).
import network
from arl import clock

WAIT_MIN_MS, WAIT_MAX_MS = 1000, 30000


class WiFi:
    def __init__(self, ssid, password, name=None, wlan=None):
        self.ssid, self.password = ssid, password
        if name:
            try:
                network.hostname(name)
            except Exception:
                pass                     # old firmware without network.hostname
        self.wlan = wlan or network.WLAN(network.STA_IF)
        self.wlan.active(True)
        self.wait = WAIT_MIN_MS
        self.tried = None
        self.was_up = False

    def keep(self):
        """call every turn. Returns True while connected (and retries with backoff while not)."""
        if self.wlan.isconnected():
            self.was_up, self.wait = True, WAIT_MIN_MS
            return True
        self.was_up = False
        if self.tried is None or clock.since(self.tried) > self.wait:
            self.tried = clock.now()
            self.wait = min(self.wait * 2, WAIT_MAX_MS)
            try:
                self.wlan.disconnect()
            except Exception:
                pass
            self.wlan.connect(self.ssid, self.password)
            return self.wlan.isconnected()
        return False

    def ip(self):
        return self.wlan.ifconfig()[0]
