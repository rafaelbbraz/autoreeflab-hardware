# http_client.py — minimal HTTP/1.1 client over `socket` (+ `ssl` for https). The SAME code runs on MicroPython (Pico W)
# and on CPython (tests). One request per connection (`Connection: close`), timeout on every socket operation,
# Content-Length / chunked / until-close responses, JSON in and out, optional streamed request body (a function that
# returns an iterable of bytes, with a known length, so a 500-event batch never has to sit in RAM), retry with exponential backoff on network
# errors and 5xx (4xx is an answer, never retried). Responses larger than max_body are refused (RAM).
#
# TLS (NEXT.md step 9): HTTPS ALWAYS verifies the server. The CA bundle is a file in flash (CA_FILE = ca.der: the
# root certificates in DER, one after the other; shipped: ISRG Root X1 for Let's Encrypt + Amazon Root CA 1), loaded
# on the first HTTPS call (or with load_ca()/set_ca()). The context requires the certificate (CERT_REQUIRED) and
# checks the hostname (CPython: check_hostname; MicroPython: server_hostname goes to mbedtls, which checks the
# certificate name). It fails closed: no bundle, a certificate that does not chain to it or a wrong name raise
# TLSError (an OSError: the caller treats it as "no network") and nothing is sent; it is never retried.
# The same code runs on CPython (tests, pc.py): ssl.SSLContext(PROTOCOL_TLS_CLIENT) without the system roots.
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
CA_FILE = "ca.der"
VERIFY_FAILED = 0x2700       # mbedtls MBEDTLS_ERR_X509_CERT_VERIFY_FAILED (MicroPython raises OSError(-0x2700, …))
_ca = None                   # list of DER certificates, or None (not loaded yet)
_ctx = None                  # the TLS context, built once (the parsed roots stay in RAM)


class TLSError(OSError):
    """HTTPS refused (fail closed): no CA bundle, or the server certificate / hostname did not verify"""


class Response:
    def __init__(self, status, headers, body):
        self.status, self.headers, self.body = status, headers, body

    def json(self):
        return json.loads(self.body) if self.body else None


def split_der(blob):
    """concatenated DER certificates → list of bytes (each one an ASN.1 SEQUENCE). ValueError if it is not DER."""
    out, i, n = [], 0, len(blob)
    while i < n:
        if blob[i] != 0x30 or i + 2 > n:
            raise ValueError("not a DER certificate at byte %d" % i)
        size, head = blob[i + 1], 2
        if size & 0x80:
            k = size & 0x7F
            size, head = int.from_bytes(bytes(blob[i + 2:i + 2 + k]), "big"), 2 + k
        end = i + head + size
        if end > n:
            raise ValueError("DER certificate cut at byte %d" % i)
        out.append(bytes(blob[i:end]))
        i = end
    return out


def set_ca(der_bytes):
    """the trusted roots: concatenated DER certificates (None = forget them; the next HTTPS call reads CA_FILE)"""
    global _ca, _ctx
    _ca = split_der(der_bytes) if der_bytes else None
    _ctx = None


def load_ca(path=None):
    """reads the CA bundle from flash (default CA_FILE) → number of certificates. OSError if the file is missing."""
    with open(path or CA_FILE, "rb") as f:
        set_ca(f.read())
    return len(_ca or ())


def tls_context():
    """the verifying TLS context (built once). TLSError without a CA bundle."""
    global _ctx, _ca
    if _ctx is not None:
        return _ctx
    if ssl is None:
        raise TLSError("no TLS on this firmware")
    if _ca is None:
        try:
            load_ca()
        except (OSError, ValueError):
            pass
    if not _ca:
        raise TLSError("no CA bundle (%s): HTTPS refused" % CA_FILE)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.verify_mode = ssl.CERT_REQUIRED
    if hasattr(ctx, "check_hostname"):                   # CPython; MicroPython checks the name given in wrap_socket
        ctx.check_hostname = True
    for der in _ca:                                      # MicroPython: one certificate per call (mbedtls appends)
        ctx.load_verify_locations(cadata=der)
    _ctx = ctx
    _ca = []                                             # mbedtls keeps its own parsed copy: free ours (~2.2 KB)
    return ctx


def _verify_failed(e):
    cls = getattr(ssl, "SSLCertVerificationError", None)
    if cls is not None and isinstance(e, cls):
        return True
    code = e.args[0] if e.args else None
    return (isinstance(code, int) and abs(code) == VERIFY_FAILED) or "VERIFY" in str(e).upper()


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
    ctx = ctx or tls_context()
    try:
        return ctx.wrap_socket(s, server_hostname=host)
    except OSError as e:
        if isinstance(e, TLSError) or not _verify_failed(e):
            raise
        raise TLSError("the server certificate for %s did not verify (%s): HTTPS refused" % (host, e))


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
    if tls and ssl_context is None:
        tls_context()                                    # no bundle: refuse before connecting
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
        except OSError as e:
            if attempt >= retries or isinstance(e, TLSError):   # a certificate that does not verify will not later
                raise
        attempt += 1
        sleep(wait)
        wait *= 2
