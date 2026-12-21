# http_client.py — minimal HTTP/1.1 client over `socket` (+ `ssl` for https). The SAME code runs on MicroPython (Pico W)
# and on CPython (tests). One request per connection (`Connection: close`), timeout on every socket operation,
# Content-Length / chunked / until-close responses, JSON in and out, optional streamed request body (a function that
# returns an iterable of bytes, with a known length, so a 500-event batch never has to sit in RAM), retry with exponential backoff on network
# errors and 5xx (4xx is an answer, never retried). Responses larger than max_body are refused (RAM).
#
# TLS on the Pico: MicroPython has no CA bundle. If a CA file (DER) is given with set_ca(), the server certificate is
# verified; otherwise the connection is encrypted but not authenticated (PENDING, see README).
import json
import socket

try:
    import ssl
except ImportError:          # MicroPython built without TLS
    ssl = None

from arl import clock

BUF = 512
MAX_BODY = 65536
MAX_HEADER = 4096
_ca = None


class Response:
    def __init__(self, status, headers, body):
        self.status, self.headers, self.body = status, headers, body

    def json(self):
        return json.loads(self.body) if self.body else None


def set_ca(der_bytes):
    global _ca
    _ca = der_bytes


def parse_url(url):
    """→ (https, host, port, path)"""
    if url.startswith("https://"):
        tls, rest = True, url[8:]
    elif url.startswith("http://"):
        tls, rest = False, url[7:]
    else:
        raise ValueError("unsupported URL: %s" % url)
    i = rest.find("/")
    hostport, path = (rest, "/") if i < 0 else (rest[:i], rest[i:])
    if ":" in hostport:
        host, port = hostport.rsplit(":", 1)
        port = int(port)
    else:
        host, port = hostport, 443 if tls else 80
    return tls, host, port, path


def _wrap(s, host, ctx):
    if ssl is None:
        raise OSError("no TLS on this firmware")
    if ctx is None:
        if hasattr(ssl, "create_default_context"):       # CPython
            ctx = ssl.create_default_context()
        else:                                            # MicroPython ≥ 1.22
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            if _ca is not None:
                ctx.load_verify_locations(cadata=_ca)
                ctx.verify_mode = ssl.CERT_REQUIRED
            else:
                ctx.verify_mode = ssl.CERT_NONE
    return ctx.wrap_socket(s, server_hostname=host)


class _Reader:
    """small buffered reader on top of recv/read (plain and TLS sockets differ between the two Pythons)"""

    def __init__(self, s):
        self.recv = getattr(s, "recv", None) or s.read
        self.buf = b""

    def _more(self):
        d = self.recv(BUF)
        if not d:
            return False
        self.buf += d
        return True

    def line(self):
        while b"\r\n" not in self.buf:
            if len(self.buf) > MAX_HEADER:
                raise OSError("header line too long")
            if not self._more():
                raise OSError("connection closed in the headers")
        i = self.buf.index(b"\r\n")
        ln, self.buf = self.buf[:i], self.buf[i + 2:]
        return ln

    def exactly(self, n):
        while len(self.buf) < n:
            if not self._more():
                raise OSError("connection closed in the body")
        d, self.buf = self.buf[:n], self.buf[n:]
        return d

    def rest(self, limit):
        while self._more():
            if len(self.buf) > limit:
                raise OSError("response larger than %d bytes" % limit)
        d, self.buf = self.buf, b""
        return d


def _write_all(s, data):
    w = getattr(s, "sendall", None)
    if w is not None:
        w(data)
        return
    while data:                                      # MicroPython TLS socket: write() may be partial
        n = s.write(data)
        data = data[n:] if n else data


def _once(method, url, body, length, headers, timeout_s, max_body, ssl_context):
    tls, host, port, path = parse_url(url)
    addr = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)[0][-1]
    s = socket.socket()
    try:
        s.settimeout(timeout_s)
        s.connect(addr)
        if tls:
            s = _wrap(s, host, ssl_context)
        h = "%s %s HTTP/1.1\r\nHost: %s\r\nConnection: close\r\nUser-Agent: autoreeflab\r\n" % (method, path, host)
        for k in headers:
            h += "%s: %s\r\n" % (k, headers[k])
        if body is not None or method in ("POST", "PUT", "PATCH"):
            h += "Content-Length: %d\r\n" % (length or 0)
        _write_all(s, (h + "\r\n").encode())
        if isinstance(body, (bytes, bytearray)):
            _write_all(s, body)
        elif body is not None:
            for part in body():
                _write_all(s, part)
        rd = _Reader(s)
        status_line = rd.line().decode()
        parts = status_line.split(" ")
        if len(parts) < 2 or not parts[0].startswith("HTTP/"):
            raise OSError("bad status line: %s" % status_line[:60])
        status = int(parts[1])
        hdrs = {}
        while True:
            ln = rd.line()
            if not ln:
                break
            i = ln.find(b":")
            if i > 0:
                hdrs[ln[:i].decode().strip().lower()] = ln[i + 1:].decode().strip()
        if "chunked" in hdrs.get("transfer-encoding", ""):
            data = b""
            while True:
                n = int(rd.line().split(b";")[0].strip(), 16)
                if n == 0:
                    break
                if len(data) + n > max_body:
                    raise OSError("response larger than %d bytes" % max_body)
                data += rd.exactly(n)
                rd.line()
        elif "content-length" in hdrs:
            n = int(hdrs["content-length"])
            if n > max_body:
                raise OSError("response larger than %d bytes" % max_body)
            data = rd.exactly(n)
        elif method == "HEAD" or status in (204, 304):
            data = b""
        else:
            data = rd.rest(max_body)
        return Response(status, hdrs, data)
    finally:
        try:
            s.close()
        except Exception:
            pass


def request(method, url, json_body=None, body=None, length=None, headers=None, timeout_s=10, retries=0,
            backoff_ms=1000, sleep=None, max_body=MAX_BODY, ssl_context=None):
    """body: bytes, or a function returning an iterable of bytes (streamed; `length` required; called again on each
    retry). json_body: an object, sent as JSON.
    Raises OSError when the network fails on every attempt; returns the Response otherwise (any status)."""
    sleep = sleep or clock.sleep
    hdrs = dict(headers or {})
    if json_body is not None:
        body = json.dumps(json_body).encode()
        hdrs["Content-Type"] = "application/json"
    if isinstance(body, (bytes, bytearray)):
        length = len(body)
    wait = backoff_ms
    attempt = 0
    while True:
        try:
            r = _once(method, url, body, length, hdrs, timeout_s, max_body, ssl_context)
            if r.status < 500 or attempt >= retries:
                return r
        except OSError:
            if attempt >= retries:
                raise
        attempt += 1
        sleep(wait)
        wait *= 2
