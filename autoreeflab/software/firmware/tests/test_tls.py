"""Step 9 (TLS on the Pico): the HTTPS client verifies the Core certificate against the CA bundle shipped in flash
(ca.der: ISRG Root X1 + Amazon Root CA 1, DER) and the hostname, and fails closed. Real TLS with CPython against a
local HTTPS server whose certificate comes from a self-signed test CA; the MicroPython path (ssl.SSLContext with
cadata + CERT_REQUIRED, mbedtls error codes) with a fake `ssl` module."""
import hashlib
import os
import shutil
import ssl
import subprocess
import threading
from http.server import ThreadingHTTPServer

import pytest
import utime

from arl import http_client as H
from test_http_client import Handler

FIRMWARE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPENSSL = shutil.which("openssl")
SHIPPED = {   # SHA-256 of each root certificate (DER), as published by the CAs
    "ISRG Root X1": "96bcec06264976f37460779acf28c5a7cfe8a3c0aae11a8ffcee05c0bddf08c6",
    "Amazon Root CA 1": "8ecde6884f3d87b1125ba31ac3fcb13d7016de7f57cc904fe1cb97c6ae98196e",
}


@pytest.fixture(autouse=True)
def clean_ca(tmp_path):
    """every test starts with no CA loaded and the default bundle path pointing nowhere"""
    path = H.CA_FILE
    H.CA_FILE = str(tmp_path / "missing.der")
    H.set_ca(None)
    yield
    H.CA_FILE = path
    H.set_ca(None)


def _run(*args):
    subprocess.run([OPENSSL, *args], check=True, capture_output=True)


@pytest.fixture
def pki(tmp_path):
    """a test CA (self-signed) and a server certificate for localhost signed by it; → paths"""
    d = {n: str(tmp_path / n) for n in ("ca.key", "ca.pem", "ca.der", "srv.key", "srv.csr", "srv.pem", "ext")}
    _run("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", d["ca.key"], "-out", d["ca.pem"], "-days", "2",
         "-subj", "/CN=AutoReefLab test CA", "-addext", "basicConstraints=critical,CA:TRUE",
         "-addext", "keyUsage=critical,keyCertSign,cRLSign")
    _run("x509", "-in", d["ca.pem"], "-outform", "DER", "-out", d["ca.der"])
    _run("req", "-newkey", "rsa:2048", "-nodes", "-keyout", d["srv.key"], "-out", d["srv.csr"], "-subj", "/CN=localhost")
    with open(d["ext"], "w") as f:
        f.write("subjectAltName=DNS:localhost\nbasicConstraints=CA:FALSE\nextendedKeyUsage=serverAuth\n")
    _run("x509", "-req", "-in", d["srv.csr"], "-CA", d["ca.pem"], "-CAkey", d["ca.key"], "-CAcreateserial",
         "-out", d["srv.pem"], "-days", "1", "-extfile", d["ext"])
    return d


@pytest.fixture
def https(pki):
    utime.use_real()
    Handler.hits = {}
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    sctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    sctx.load_cert_chain(pki["srv.pem"], pki["srv.key"])
    srv.socket = sctx.wrap_socket(srv.socket, server_side=True)
    srv.handle_error = lambda *a: None             # the rejected handshakes are expected
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def _ca(pki):
    with open(pki["ca.der"], "rb") as f:
        return f.read()


# ------------------------------------------------------------------------------------------------ the shipped bundle
def test_shipped_bundle_is_isrg_root_x1_and_amazon_root_ca_1():
    with open(os.path.join(FIRMWARE, "ca.der"), "rb") as f:
        blob = f.read()
    certs = H.split_der(blob)
    assert [hashlib.sha256(c).hexdigest() for c in certs] == list(SHIPPED.values())
    assert len(blob) < 2400                          # small: it is parsed into RAM on the Pico


def test_split_der_refuses_what_is_not_der():
    with pytest.raises(ValueError):
        H.split_der(b"-----BEGIN CERTIFICATE-----")
    with pytest.raises(ValueError):
        H.split_der(b"\x30\x82\x05\x00\x01\x02")      # says 1280 bytes, has 2


def test_load_ca_reads_the_bundle_from_flash():
    assert H.load_ca(os.path.join(FIRMWARE, "ca.der")) == 2


def test_the_bundle_in_flash_is_loaded_by_default(tmp_path):
    shutil.copy(os.path.join(FIRMWARE, "ca.der"), str(tmp_path / "ca.der"))
    H.CA_FILE = str(tmp_path / "ca.der")
    ctx = H.tls_context()
    assert ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname
    assert len(ctx.get_ca_certs()) == 2


# ------------------------------------------------------------------------------------------------ real TLS (CPython)
@pytest.mark.skipif(not OPENSSL, reason="openssl not installed")
def test_accepted_when_the_core_ca_is_configured(pki, https):
    H.set_ca(_ca(pki))
    r = H.request("GET", "https://localhost:%d/json" % https)
    assert r.status == 200 and r.json()["ok"] is True


@pytest.mark.skipif(not OPENSSL, reason="openssl not installed")
def test_a_bundle_with_the_ca_among_others_is_accepted(pki, https):
    with open(os.path.join(FIRMWARE, "ca.der"), "rb") as f:
        H.set_ca(f.read() + _ca(pki))
    assert H.request("GET", "https://localhost:%d/json" % https).status == 200


@pytest.mark.skipif(not OPENSSL, reason="openssl not installed")
def test_rejected_with_another_ca_and_nothing_is_sent(pki, https):
    H.load_ca(os.path.join(FIRMWARE, "ca.der"))       # the production roots do not know the test CA
    slept = []
    with pytest.raises(H.TLSError) as e:
        H.request("POST", "https://localhost:%d/x" % https, json_body={"token": "secret"}, retries=3, sleep=slept.append)
    assert "did not verify" in str(e.value) and "localhost" in str(e.value)
    assert Handler.hits == {} and slept == []         # no request left the device, and it is not retried


@pytest.mark.skipif(not OPENSSL, reason="openssl not installed")
def test_rejected_when_the_hostname_does_not_match(pki, https):
    H.set_ca(_ca(pki))
    with pytest.raises(H.TLSError):
        H.request("GET", "https://127.0.0.1:%d/json" % https)   # the certificate is for localhost only


def test_fails_closed_without_a_ca_bundle(https):
    with pytest.raises(H.TLSError) as e:
        H.request("GET", "https://localhost:%d/json" % https, retries=2, sleep=lambda ms: None)
    assert "no CA bundle" in str(e.value)
    assert Handler.hits == {}


def test_http_still_works_without_a_ca():
    assert H.parse_url("http://127.0.0.1:3000/x")[0] is False      # plain http (local Core) needs no bundle


# ------------------------------------------------------------------------------------------- MicroPython ssl (fake)
class FakeMpContext:
    """MicroPython ≥ 1.22 ssl.SSLContext: no check_hostname; cadata takes ONE certificate (DER) per call"""
    instances = []

    def __init__(self, protocol):
        self.protocol, self.verify_mode, self.cadata, self.wrapped = protocol, None, [], []
        FakeMpContext.instances.append(self)

    def load_verify_locations(self, cadata=None):
        assert isinstance(cadata, bytes) and cadata[0] == 0x30
        self.cadata.append(cadata)

    def wrap_socket(self, s, server_hostname=None):
        self.wrapped.append(server_hostname)
        if FakeMp.fail is not None:
            raise OSError(*FakeMp.fail)
        return s


class FakeMp:
    PROTOCOL_TLS_CLIENT, CERT_NONE, CERT_REQUIRED = 1, 0, 2
    SSLContext = FakeMpContext
    fail = None


@pytest.fixture
def micropython_ssl(monkeypatch):
    FakeMpContext.instances, FakeMp.fail = [], None
    monkeypatch.setattr(H, "ssl", FakeMp)
    H.set_ca(None)
    return FakeMp


def test_micropython_context_requires_the_certificate_and_loads_each_root(micropython_ssl):
    H.load_ca(os.path.join(FIRMWARE, "ca.der"))
    ctx = H.tls_context()
    assert ctx.protocol == FakeMp.PROTOCOL_TLS_CLIENT and ctx.verify_mode == FakeMp.CERT_REQUIRED
    assert [hashlib.sha256(c).hexdigest() for c in ctx.cadata] == list(SHIPPED.values())
    assert H.tls_context() is ctx                      # parsed once, kept (RAM: see README)
    H._wrap(object(), "core.example.com", None)
    assert ctx.wrapped == ["core.example.com"]         # SNI + mbedtls hostname check


def test_micropython_verify_failure_becomes_a_clear_tls_error(micropython_ssl):
    H.load_ca(os.path.join(FIRMWARE, "ca.der"))
    FakeMp.fail = (-9984, "MBEDTLS_ERR_X509_CERT_VERIFY_FAILED")
    with pytest.raises(H.TLSError) as e:
        H._wrap(object(), "core.example.com", None)
    assert "did not verify" in str(e.value)
    FakeMp.fail = (-29312, "MBEDTLS_ERR_SSL_CONN_EOF")    # another TLS error stays a plain network error
    with pytest.raises(OSError) as e:
        H._wrap(object(), "core.example.com", None)
    assert not isinstance(e.value, H.TLSError)


def test_micropython_without_bundle_fails_closed(micropython_ssl):
    with pytest.raises(H.TLSError):
        H._wrap(object(), "core.example.com", None)
    assert FakeMpContext.instances == []
