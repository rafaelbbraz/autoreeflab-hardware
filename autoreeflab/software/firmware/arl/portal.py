# portal.py — setup mode of a standalone instrument (STANDALONE.md, journey 3).
# The tower opens an OPEN access point "AutoReefLab-XXXX" (last 4 hex of the device id; the Pico W answers on
# 192.168.4.1) and serves a tiny portal:
#   GET  /        form (home network from the scan list, password, pairing code, optional core_url) + error message
#   GET  /scan    JSON {"networks": [{"ssid", "rssi", "secure"}]}
#   POST /setup   form-urlencoded ssid, password, code, core_url → joins the home Wi-Fi (STA and AP run together),
#                 claims the device on the Core (POST /api/device/claim), saves Wi-Fi + token, answers the success page
#   GET  /status  JSON {"state": waiting|done|error, "error", "device_id", "ap", "ssid"}
#   anything else → 302 to / (helps phones that probe for a captive portal)
# Errors go back to the form with the message: wifi_failed, invalid_code, expired_code, device_owned, no_internet
# (spec) plus invalid_request (claim 422: generic setup error), rate_limited (claim 429: try again in a minute) and
# tls_failed (the Core certificate did not verify: http_client.TLSError). Before the claim the clock is set (NTP):
# HTTPS checks the certificate dates. Every standalone kind (tower, probes, fluorometer, power-box) uses this portal.
# The visible text comes from portal_text (data table, per kind); nothing user-facing is written here.
# HttpServer: non-blocking, a few clients at a time, one request per connection (same style as the old TcpServer).
import json
import socket
import errno
import arl
from arl import clock, http_client
from arl.portal_text import text_for

JOIN_MS = 20000
JOIN_POLL_MS = 200
CLAIM_ERRORS = {404: "invalid_code", 410: "expired_code", 409: "device_owned", 422: "invalid_request", 429: "rate_limited"}
_WAIT = (errno.EAGAIN, getattr(errno, "EWOULDBLOCK", errno.EAGAIN), getattr(errno, "ETIMEDOUT", 110))


# ====================================================================================================== helpers
def _unquote_plus(s):
    s = s.replace("+", " ")
    if "%" not in s:
        return s
    out = bytearray()
    i, b = 0, s.encode()
    while i < len(b):
        if b[i] == 37 and i + 2 < len(b):      # "%XX"
            try:
                out.append(int(b[i + 1:i + 3], 16))
                i += 3
                continue
            except ValueError:
                pass
        out.append(b[i])
        i += 1
    return out.decode()


def parse_form(body):
    """application/x-www-form-urlencoded → dict (UTF-8)"""
    d = {}
    for part in body.decode().split("&"):
        if not part:
            continue
        k, _, v = part.partition("=")
        d[_unquote_plus(k)] = _unquote_plus(v)
    return d


def escape(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ====================================================================================================== portal logic
class Portal:
    def __init__(self, settings, sta, ap, model, default_core_url=None, request=None, wait=None, kind="tower",
                 sync_time=None):
        self.settings, self.sta, self.ap, self.model, self.kind = settings, sta, ap, model, kind
        self.text = text_for(kind)
        self.sync_time = sync_time      # sets the clock before the claim (HTTPS checks the certificate dates)
        self.default_core_url = default_core_url or settings.get("core_url")
        self.request = request or http_client.request
        self.wait = wait or clock.sleep
        self.state, self.error, self.ssid = "waiting", None, None
        self.networks = []
        self.done = False

    def start(self):
        self.ap.config(essid=self.settings.ap_name(), security=0)
        self.ap.active(True)
        self.sta.active(True)
        self.scan()

    def stop(self):
        self.ap.active(False)

    def scan(self):
        seen = {}
        try:
            found = self.sta.scan()
        except OSError:
            found = []
        for ssid, _bssid, _ch, rssi, security, _hidden in found:
            try:
                name = ssid.decode()
            except UnicodeError:
                continue
            if name and (name not in seen or rssi > seen[name]["rssi"]):
                seen[name] = {"ssid": name, "rssi": rssi, "secure": security != 0}
        self.networks = sorted(seen.values(), key=lambda n: -n["rssi"])[:20]
        return self.networks

    # ------------------------------------------------------------------ HTTP
    def handle(self, method, path, body):
        """→ (status, content type, body bytes)"""
        path = path.split("?")[0]
        if method == "GET" and path == "/":
            return 200, "text/html; charset=utf-8", self.page_form()
        if method == "GET" and path == "/scan":
            self.scan()
            return 200, "application/json", json.dumps({"networks": self.networks}).encode()
        if method == "GET" and path == "/status":
            return 200, "application/json", json.dumps(self.status()).encode()
        if method == "POST" and path == "/setup":
            self.setup(parse_form(body))
            if self.done:
                return 200, "text/html; charset=utf-8", self.page_done()
            return 200, "text/html; charset=utf-8", self.page_form()
        return 302, "text/plain", b""

    def status(self):
        return {"state": self.state, "error": self.error, "device_id": self.settings.device_id,
                "ap": self.settings.ap_name(), "ssid": self.ssid}

    # ------------------------------------------------------------------ setup
    def _fail(self, code):
        self.state, self.error = "error", code
        return False

    def join(self, ssid, password):
        try:
            self.sta.disconnect()
        except Exception:
            pass
        self.sta.connect(ssid, password)
        t0 = clock.now()
        while clock.since(t0) < JOIN_MS:
            if self.sta.isconnected():
                return True
            if self.sta.status() < 0:
                break
            self.wait(JOIN_POLL_MS)
        try:
            self.sta.disconnect()
        except Exception:
            pass
        return False

    def setup(self, form):
        ssid = form.get("ssid", "").strip()
        password = form.get("password", "")
        code = form.get("code", "").strip()
        url = form.get("core_url", "").strip().rstrip("/") or self.default_core_url.rstrip("/")
        self.ssid, self.error, self.state = ssid, None, "joining"
        if not ssid or not self.join(ssid, password):
            return self._fail("wifi_failed")
        if not code:
            return self._fail("invalid_code")
        self.state = "claiming"
        if self.sync_time is not None:
            try:
                self.sync_time()
            except Exception:
                pass                         # no NTP: plain http works; https then fails as tls_failed
        try:
            r = self.request("POST", url + "/api/device/claim", timeout_s=5, retries=1, sleep=self.wait,
                             json_body={"code": code, "device_id": self.settings.device_id, "kind": self.kind,
                                        "model": self.model, "firmware": arl.FIRMWARE})
        except http_client.TLSError:
            return self._fail("tls_failed")
        except (OSError, ValueError):
            return self._fail("no_internet")
        if r.status not in (200, 201):
            return self._fail(CLAIM_ERRORS.get(r.status, "no_internet"))
        try:
            data = r.json()
            token = data["token"]
        except (ValueError, KeyError, TypeError):
            return self._fail("no_internet")
        self.settings.update(wifi_ssid=ssid, wifi_password=password, core_url=url, token=token,
                             poll_s=data.get("poll_s") or 60)
        self.state, self.done = "done", True
        return True

    # ------------------------------------------------------------------ pages
    def _page(self, inner):
        return ("<!doctype html><html lang=\"%s\"><head><meta charset=\"utf-8\">"
                "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>%s</title><style>"
                "body{font-family:system-ui,sans-serif;background:#f4f1ea;color:#2b2b2b;margin:0;padding:16px}"
                "main{max-width:420px;margin:auto}label{display:block;margin:14px 0 4px;font-weight:600}"
                "input{width:100%%;box-sizing:border-box;padding:10px;font-size:16px;border:1px solid #bbb;border-radius:6px}"
                "button{margin-top:18px;width:100%%;padding:12px;font-size:16px;background:#2b2b2b;color:#fff;border:0;"
                "border-radius:6px}.err{background:#fde8e6;border:1px solid #e0a39c;padding:10px;border-radius:6px}"
                "small{color:#666}</style></head><body><main>%s</main></body></html>"
                % (self.text["lang"], escape(self.text["title"]), inner)).encode()

    def page_form(self):
        t = self.text
        err = ""
        if self.error:
            err = '<p class="err">%s</p>' % escape(t["errors"].get(self.error, self.error))
        opts = "".join('<option value="%s">' % escape(n["ssid"]) for n in self.networks)
        first = escape(self.ssid or (self.networks[0]["ssid"] if self.networks else ""))
        nets = ("<small>%s</small>" % escape(t["no_networks"])) if not self.networks else \
            "<small>%s</small>" % " · ".join(escape(n["ssid"]) for n in self.networks)
        inner = ('<h1>%s</h1><p>%s</p>%s<form method="post" action="/setup">'
                 '<label for="ssid">%s</label><input id="ssid" name="ssid" list="nets" value="%s" required>'
                 '<datalist id="nets">%s</datalist>%s'
                 '<label for="password">%s</label><input id="password" name="password" type="password">'
                 '<label for="code">%s</label><input id="code" name="code" maxlength="16" autocapitalize="characters" required>'
                 '<details><summary>%s</summary><input id="core_url" name="core_url" type="url" placeholder="%s"></details>'
                 '<button type="submit">%s</button></form><p><a href="/">%s</a></p><p><small>%s: %s</small></p>'
                 % (escape(t["title"]), escape(t["intro"]), err, escape(t["ssid"]), first, opts, nets,
                    escape(t["password"]), escape(t["code"]), escape(t["core_url"]), escape(self.default_core_url),
                    escape(t["submit"]), escape(t["rescan"]), escape(t["device"]), escape(self.settings.device_id)))
        return self._page(inner)

    def page_done(self):
        return self._page("<h1>%s</h1><p>%s</p>" % (escape(self.text["done_title"]), escape(self.text["done_body"])))


# ====================================================================================================== HTTP server
class HttpServer:
    MAX_CLIENTS = 3
    MAX_REQUEST = 4096
    CLIENT_MS = 5000

    def __init__(self, port=80, host="0.0.0.0"):
        self.port, self.host = port, host
        self.srv = None
        self.clients = []           # [socket, buffer, t0]

    def open(self):
        self.close()
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(socket.getaddrinfo(self.host, self.port)[0][-1])
        s.listen(2)
        s.setblocking(False)
        self.srv = s
        return self

    def real_port(self):
        return self.srv.getsockname()[1]

    def close(self):
        for c in self.clients:
            self._drop(c)
        self.clients = []
        if self.srv is not None:
            try:
                self.srv.close()
            except OSError:
                pass
            self.srv = None

    @staticmethod
    def _drop(c):
        try:
            c[0].close()
        except OSError:
            pass

    def _accept(self):
        while self.srv is not None:
            try:
                s, _ = self.srv.accept()
            except OSError:
                return
            s.setblocking(False)
            if len(self.clients) >= self.MAX_CLIENTS:
                self._drop(self.clients.pop(0))
            self.clients.append([s, b"", clock.now()])

    @staticmethod
    def _complete(buf):
        """→ (method, path, body) when the whole request arrived, else None"""
        i = buf.find(b"\r\n\r\n")
        if i < 0:
            return None
        head = buf[:i].decode()
        lines = head.split("\r\n")
        parts = lines[0].split(" ")
        n = 0
        for ln in lines[1:]:
            k, _, v = ln.partition(":")
            if k.strip().lower() == "content-length":
                n = int(v.strip() or 0)
        body = buf[i + 4:]
        if len(body) < n:
            return None
        return parts[0], parts[1] if len(parts) > 1 else "/", body[:n]

    def poll(self, handler):
        """one turn: accept, read, answer every complete request. handler(method, path, body) → (status, type, body)"""
        self._accept()
        for c in list(self.clients):
            try:
                d = c[0].recv(512)
                if not d:
                    self.clients.remove(c)
                    self._drop(c)
                    continue
                c[1] += d
            except OSError as e:
                if not (e.args and e.args[0] in _WAIT):
                    self.clients.remove(c)
                    self._drop(c)
                    continue
            req = None
            try:
                req = self._complete(c[1])
            except (ValueError, UnicodeError):
                req = ("BAD", "/", b"")
            if req is None:
                if len(c[1]) > self.MAX_REQUEST or clock.since(c[2]) > self.CLIENT_MS:
                    self.clients.remove(c)
                    self._drop(c)
                continue
            self.clients.remove(c)
            if req[0] == "BAD":
                status, ctype, body = 400, "text/plain", b""
            else:
                status, ctype, body = handler(req[0], req[1], req[2])
            self._answer(c[0], status, ctype, body)
            self._drop(c)

    @staticmethod
    def _answer(s, status, ctype, body):
        reason = {200: "OK", 302: "Found", 400: "Bad Request"}.get(status, "OK")
        head = "HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %d\r\nConnection: close\r\nCache-Control: no-store\r\n" \
            % (status, reason, ctype, len(body))
        if status == 302:
            head += "Location: /\r\n"
        data = (head + "\r\n").encode() + body
        try:
            s.settimeout(2)
        except OSError:
            pass
        try:
            while data:
                n = s.send(data)
                data = data[n:]
        except OSError:
            pass
