# settings.py — what the tower keeps in flash between restarts (standalone mode):
#   settings.json  wifi_ssid, wifi_password, core_url, token, poll_s, device_id
#   config.json    the last configuration fetched from the Core (protocols, schedules)
# Every write is atomic: the new content goes to <file>.tmp and then os.rename() replaces the old file, so a power cut
# in the middle never leaves a half-written file behind (littlefs rename is atomic). A file that does not parse is
# treated as absent (the tower falls back to setup mode instead of crashing).
# Factory reset (button held RESET_HOLD_MS or the Core `factory_reset` command) clears the Wi-Fi, the token and the
# last config; the core_url and the device id stay.
import json
import os
from arl import clock

DEFAULT_CORE_URL = "https://app.autoreeflab.com"  # production Core (user decision 2026-12-21); the portal can override it
FILE, CONFIG_FILE = "settings.json", "config.json"
RESET_KEYS = ("wifi_ssid", "wifi_password", "token", "poll_s")


def device_id(uid, kind="tower"):
    """kind + "-" + the last 12 hex digits of machine.unique_id() (lowercase; fits the contract `edge` pattern)"""
    h = "".join("%02x" % b for b in uid)
    return "%s-%s" % (kind, h[-12:])


def join(root, name):
    return name if root in ("", ".") else root + "/" + name


def read_json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path, obj):
    """atomic: temp file + rename"""
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
    try:
        os.rename(tmp, path)
    except OSError:                      # a file system whose rename does not replace: remove, then rename
        remove(path)
        os.rename(tmp, path)


def remove(path):
    try:
        os.remove(path)
    except OSError:
        pass


class Settings:
    def __init__(self, root=".", unique_id=None, kind="tower"):
        self.root = root
        self.path = join(root, FILE)
        if unique_id is None:
            import machine
            unique_id = machine.unique_id()
        self.device_id = device_id(unique_id, kind)
        self.kind = kind
        d = read_json(self.path, {})
        self.data = d if isinstance(d, dict) else {}

    def get(self, key, default=None):
        if key == "core_url":
            return self.data.get(key) or DEFAULT_CORE_URL
        return self.data.get(key, default)

    def update(self, **values):
        for k in values:
            self.data[k] = values[k]
        self.data["device_id"] = self.device_id
        write_json(self.path, self.data)

    def configured(self):
        return bool(self.data.get("wifi_ssid")) and bool(self.data.get("token"))

    def ap_name(self):
        return "AutoReefLab-" + self.device_id[-4:].upper()

    def load_config(self):
        return read_json(join(self.root, CONFIG_FILE))

    def save_config(self, cfg):
        write_json(join(self.root, CONFIG_FILE), cfg)

    def clear_config(self):
        remove(join(self.root, CONFIG_FILE))

    def clear_token(self):
        self.data.pop("token", None)
        self.update()

    def factory_reset(self):
        for k in RESET_KEYS:
            self.data.pop(k, None)
        self.update()
        self.clear_config()


class ResetButton:
    """factory reset button (pull-up, pressed = 0). poll() every loop turn: True ONCE when held for hold_ms."""

    def __init__(self, read, hold_ms=10000):
        self.read, self.hold_ms = read, hold_ms
        self.t0 = None
        self.fired = False

    def poll(self):
        if self.read():
            self.t0, self.fired = None, False
            return False
        if self.t0 is None:
            self.t0 = clock.now()
        if not self.fired and clock.since(self.t0) >= self.hold_ms:
            self.fired = True
            return True
        return False
