"""MicroPython `network` shim for the PC. PC ONLY: on the PC the network already exists, so by default the Wi-Fi
"connects" at once. Tests (and pc.py --fake-wifi) can describe the networks around with simulate({ssid: password}):
then scan() lists them and connect() succeeds only with the right password (status codes as on the Pico W)."""
STA_IF, AP_IF = 0, 1
STAT_IDLE, STAT_CONNECTING, STAT_GOT_IP = 0, 1, 3
STAT_CONNECT_FAIL, STAT_NO_AP_FOUND, STAT_WRONG_PASSWORD = -1, -2, -3
_name = "arl"
networks = None          # None = any SSID connects (the PC network); dict = only these networks exist


def hostname(n=None):
    global _name
    if n is None:
        return _name
    _name = n


def simulate(nets):
    """nets = {ssid: password} (None = back to "any network connects")"""
    global networks
    networks = None if nets is None else dict(nets)


class WLAN:
    def __init__(self, interface=STA_IF):
        self.interface = interface
        self._active, self._status = False, STAT_IDLE
        self.drop = False            # tests: simulates the router going down
        self.joined = None           # ssid of the last successful connect
        self._config = {}

    def active(self, a=None):
        if a is None:
            return self._active
        self._active = bool(a)
        if not a:
            self._status = STAT_IDLE

    def connect(self, ssid=None, password=None):
        if not self._active:
            self._status = STAT_CONNECT_FAIL
        elif networks is None:
            self._status = STAT_GOT_IP
        elif ssid not in networks:
            self._status = STAT_NO_AP_FOUND
        elif networks[ssid] != (password or ""):
            self._status = STAT_WRONG_PASSWORD
        else:
            self._status = STAT_GOT_IP
        if self._status == STAT_GOT_IP:
            self.joined = ssid

    def disconnect(self):
        self._status = STAT_IDLE

    def isconnected(self):
        return self._status == STAT_GOT_IP and not self.drop

    def status(self, *a):
        if self._status == STAT_GOT_IP and self.drop:
            return STAT_CONNECT_FAIL
        return self._status

    def scan(self):
        """(ssid, bssid, channel, RSSI, security, hidden) like the Pico W"""
        nets = networks if networks is not None else {}
        return [(s.encode(), b"\x00" * 6, 6, -40 - 7 * i, 3 if nets[s] else 0, 0) for i, s in enumerate(sorted(nets))]

    def config(self, *args, **kw):
        if args:
            return self._config.get(args[0])
        self._config.update(kw)

    def ifconfig(self):
        if self.interface == AP_IF:
            return ("192.168.4.1", "255.255.255.0", "192.168.4.1", "192.168.4.1")
        return ("127.0.0.1", "255.0.0.0", "127.0.0.1", "127.0.0.1")
