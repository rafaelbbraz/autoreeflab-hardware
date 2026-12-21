"""Step 6: the HTTP(S) client (socket + ssl, same code on MicroPython and CPython) against a local http.server."""
import json
import os
import shutil
import socket
import ssl
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
import utime

from arl import http_client as H


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    hits = {}

    def log_message(self, *a):
        pass

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def _send(self, status, data, ctype="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        Handler.hits[self.path] = Handler.hits.get(self.path, 0) + 1
        if self.path == "/json":
            return self._send(200, json.dumps({"ok": True, "auth": self.headers.get("Authorization"),
                                               "fw": self.headers.get("X-Firmware")}).encode())
        if self.path == "/chunked":
            self.send_response(200)
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            for part in (b'{"a": [1, ', b"2, 3], ", b'"b": "x' + b"y" * 3000 + b'"}'):
                self.wfile.write(b"%x\r\n%s\r\n" % (len(part), part))
            self.wfile.write(b"0\r\n\r\n")
            return
        if self.path == "/close":
            self.send_response(200)
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(b'{"until": "close"}')
            self.close_connection = True
            return
        if self.path == "/flaky":
            if Handler.hits[self.path] < 3:
                return self._send(503, b'{"error": "busy"}')
            return self._send(200, b'{"ok": true}')
        if self.path == "/slow":
            threading.Event().wait(2.0)
            return self._send(200, b"{}")
        if self.path == "/big":
            return self._send(200, b"x" * 200000, "text/plain")
        return self._send(404, b'{"error": "not_found"}')

    def do_POST(self):
        body = self._body()
        self._send(201, json.dumps({"echo": json.loads(body), "ctype": self.headers.get("Content-Type"),
                                    "len": len(body)}).encode())


@pytest.fixture
def server():
    utime.use_real()
    Handler.hits = {}
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield "http://127.0.0.1:%d" % srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def test_parse_url():
    assert H.parse_url("https://core.example.com/api/x?y=1") == (True, "core.example.com", 443, "/api/x?y=1")
    assert H.parse_url("http://127.0.0.1:3000") == (False, "127.0.0.1", 3000, "/")
    with pytest.raises(ValueError):
        H.parse_url("ftp://x")


def test_get_json_with_content_length_and_headers(server):
    r = H.request("GET", server + "/json", headers={"Authorization": "Bearer t0k", "X-Firmware": "0.3.0"})
    assert r.status == 200 and r.json() == {"ok": True, "auth": "Bearer t0k", "fw": "0.3.0"}


def test_chunked_response(server):
    r = H.request("GET", server + "/chunked")
    assert r.status == 200 and r.json()["a"] == [1, 2, 3] and len(r.json()["b"]) == 3001


def test_body_until_the_server_closes(server):
    assert H.request("GET", server + "/close").json() == {"until": "close"}


def test_post_json(server):
    r = H.request("POST", server + "/anything", json_body={"code": "AB12CD34", "n": 1.5})
    assert r.status == 201 and r.json()["echo"] == {"code": "AB12CD34", "n": 1.5}
    assert r.json()["ctype"] == "application/json"


def test_post_streamed_body_with_known_length(server):
    parts = [b'{"events": [', b"1, 2", b"]}"]
    r = H.request("POST", server + "/x", body=lambda: iter(parts), length=sum(len(p) for p in parts),
                  headers={"Content-Type": "application/json"})
    assert r.json()["echo"] == {"events": [1, 2]} and r.json()["len"] == 18


def test_retry_with_backoff_on_5xx(server):
    slept = []
    r = H.request("GET", server + "/flaky", retries=3, backoff_ms=100, sleep=slept.append)
    assert r.status == 200 and Handler.hits["/flaky"] == 3 and slept == [100, 200]


def test_4xx_is_not_retried(server):
    r = H.request("GET", server + "/nope", retries=3, sleep=lambda ms: None)
    assert r.status == 404 and r.json() == {"error": "not_found"} and Handler.hits["/nope"] == 1


def test_timeout_raises_oserror(server):
    with pytest.raises(OSError):
        H.request("GET", server + "/slow", timeout_s=0.3)


def test_connection_refused_raises_after_the_retries():
    utime.use_real()
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    slept = []
    with pytest.raises(OSError):
        H.request("GET", "http://127.0.0.1:%d/" % port, retries=2, backoff_ms=50, sleep=slept.append)
    assert slept == [50, 100]


def test_body_too_big_is_refused(server):
    with pytest.raises(OSError):
        H.request("GET", server + "/big", max_body=65536)


OPENSSL = shutil.which("openssl")


@pytest.mark.skipif(not OPENSSL, reason="openssl not installed")
def test_https_with_a_local_certificate(tmp_path):
    utime.use_real()
    key, crt = str(tmp_path / "k.pem"), str(tmp_path / "c.pem")
    subprocess.run([OPENSSL, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", key, "-out", crt, "-days", "1",
                    "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost"], check=True, capture_output=True)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    sctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    sctx.load_cert_chain(crt, key)
    srv.socket = sctx.wrap_socket(srv.socket, server_side=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        ctx = ssl.create_default_context(cafile=crt)
        r = H.request("GET", "https://localhost:%d/json" % srv.server_address[1], ssl_context=ctx)
        assert r.status == 200 and r.json()["ok"] is True
    finally:
        srv.shutdown()
        srv.server_close()
