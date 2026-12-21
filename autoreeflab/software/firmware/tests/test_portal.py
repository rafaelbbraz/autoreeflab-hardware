"""Step 7: setup mode — open access point AutoReefLab-XXXX, the portal (GET /, GET /scan, POST /setup, GET /status),
joining the home Wi-Fi, claiming on the Core, the error messages and the setup LED pattern."""
import json
import threading
import time
import urllib.parse
import urllib.request

import network
import pytest
import utime

from arl import portal as P
from arl import portal_text
from arl.settings import Settings
from fake_core import FakeCore


@pytest.fixture
def core():
    c = FakeCore()
    c.codes = {"GOOD1234": "ok", "OLD12345": "expired"}
    yield c
    c.close()


@pytest.fixture
def setup(tmp_path, core):
    network.simulate({"home": "secret", "neighbour <b>": ""})
    s = Settings(str(tmp_path))
    sta, ap = network.WLAN(network.STA_IF), network.WLAN(network.AP_IF)
    p = P.Portal(s, sta, ap, model="dual-tower-D4", default_core_url=core.url)
    p.start()
    yield p, s, sta, ap
    network.simulate(None)


def form(**kw):
    return urllib.parse.urlencode(kw).encode()


def test_access_point_is_open_and_named_after_the_device(setup):
    p, s, sta, ap = setup
    assert ap.active() and ap.config("essid") == "AutoReefLab-6677" and ap.config("security") == 0
    assert ap.ifconfig()[0] == "192.168.4.1" and sta.active()


def test_form_lists_the_scanned_networks_escaped(setup):
    p, *_ = setup
    status, ctype, body = p.handle("GET", "/", b"")
    html = body.decode()
    assert status == 200 and ctype.startswith("text/html")
    for field in ('name="ssid"', 'name="password"', 'name="code"', 'name="core_url"', 'action="/setup"'):
        assert field in html
    assert "home" in html and "neighbour &lt;b&gt;" in html and "<b>" not in html.split("<body>")[1].split("neighbour")[0][-5:]


def test_scan_is_json(setup):
    p, *_ = setup
    status, ctype, body = p.handle("GET", "/scan", b"")
    nets = json.loads(body)["networks"]
    assert status == 200 and ctype == "application/json"
    assert {n["ssid"] for n in nets} == {"home", "neighbour <b>"}
    assert next(n for n in nets if n["ssid"] == "home")["secure"] is True


def test_setup_joins_claims_saves_and_reports_done(setup, core):
    p, s, sta, ap = setup
    status, _, body = p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234", core_url=""))
    assert status == 200 and portal_text.TEXT["done_title"] in body.decode()
    assert core.claims[-1] == {"code": "GOOD1234", "device_id": "tower-223344556677", "kind": "tower",
                               "model": "dual-tower-D4", "firmware": P.arl.FIRMWARE}
    assert p.done and s.configured() and s.get("wifi_ssid") == "home" and s.get("core_url") == core.url
    assert s.get("token") in core.tokens and s.get("poll_s") == 60
    st = json.loads(p.handle("GET", "/status", b"")[2])
    assert st["state"] == "done" and st["error"] is None and st["device_id"] == "tower-223344556677"


def test_core_url_from_the_form_wins(setup, core):
    p, s, *_ = setup
    p.default_core_url = "http://127.0.0.1:1"
    p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234", core_url=core.url + "/"))
    assert p.done and s.get("core_url") == core.url


@pytest.mark.parametrize("fields, error", [
    ({"ssid": "home", "password": "wrong", "code": "GOOD1234"}, "wifi_failed"),
    ({"ssid": "nowhere", "password": "x", "code": "GOOD1234"}, "wifi_failed"),
    ({"ssid": "home", "password": "secret", "code": "NOPE0000"}, "invalid_code"),
    ({"ssid": "home", "password": "secret", "code": "OLD12345"}, "expired_code"),
])
def test_errors_go_back_to_the_form_with_the_message(setup, core, fields, error):
    p, s, sta, ap = setup
    status, _, body = p.handle("POST", "/setup", form(**fields))
    assert status == 200 and portal_text.TEXT["errors"][error] in body.decode() and 'name="ssid"' in body.decode()
    assert not p.done and not s.configured() and ap.active()
    st = json.loads(p.handle("GET", "/status", b"")[2])
    assert st["state"] == "error" and st["error"] == error
    if error == "wifi_failed":
        assert core.claims == []


def test_device_owned_by_another_account(setup, core):
    p, *_ = setup
    core.owned_elsewhere.add("tower-223344556677")
    body = p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))[2].decode()
    assert portal_text.TEXT["errors"]["device_owned"] in body


def test_rate_limited_and_invalid_request(setup, core):
    p, *_ = setup
    core.rate_limited = True
    body = p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))[2].decode()
    assert portal_text.TEXT["errors"]["rate_limited"] in body and p.error == "rate_limited"
    core.rate_limited = False
    p.model = ""
    body = p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))[2].decode()
    assert portal_text.TEXT["errors"]["invalid_request"] in body and p.error == "invalid_request"


def test_core_unreachable_is_no_internet(setup):
    p, s, *_ = setup
    p.default_core_url = "http://127.0.0.1:1"
    body = p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))[2].decode()
    assert portal_text.TEXT["errors"]["no_internet"] in body and not s.configured()


def test_unknown_path_redirects_to_the_form(setup):
    p, *_ = setup
    status, _, _ = p.handle("GET", "/generate_204", b"")
    assert status == 302


def test_the_portal_over_a_real_socket(setup, core):
    utime.use_real()
    p, s, *_ = setup
    srv = P.HttpServer(0, "127.0.0.1").open()
    stop = threading.Event()

    def loop():
        while not stop.is_set():
            srv.poll(p.handle)
            time.sleep(0.005)
    t = threading.Thread(target=loop, daemon=True)
    t.start()
    try:
        base = "http://127.0.0.1:%d" % srv.real_port()
        assert "home" in urllib.request.urlopen(base + "/", timeout=5).read().decode()
        assert json.loads(urllib.request.urlopen(base + "/status", timeout=5).read())["state"] == "waiting"
        r = urllib.request.urlopen(base + "/setup", data=form(ssid="home", password="secret", code="GOOD1234"), timeout=10)
        assert portal_text.TEXT["done_title"] in r.read().decode() and s.configured()
    finally:
        stop.set()
        t.join(2)
        srv.close()


def test_form_decoding():
    assert P.parse_form(b"ssid=Ana+Home&password=p%40ss%26w%C3%B5rd&code=AB12") == \
        {"ssid": "Ana Home", "password": "p@ss&w\u00f5rd", "code": "AB12"}


def test_setup_led_is_a_slow_double_blink():
    from arl.status_led import pattern
    on = [pattern(False, False, t, setup=True) for t in range(0, 2000, 50)]
    assert on[0] and not on[4] and on[6] and not on[10] and not any(on[12:])     # two short blinks per 2 s
    assert pattern(True, False, 200, setup=True) is False                         # alarm still wins


# ------------------------------------------------------------------ other standalone devices (NEXT.md step 7)
@pytest.mark.parametrize("kind, model", [("probes", "probes-sump-v1"), ("fluorometer", "fluorometer-v1"),
                                         ("power-box", "power-box-v1")])
def test_every_kind_claims_with_its_own_device_id_and_text(tmp_path, core, kind, model):
    name = portal_text.text_for(kind)["device"].lower()          # the visible words live only in portal_text.py
    tower = portal_text.text_for("tower")["device"].lower()
    network.simulate({"home": "secret"})
    try:
        s = Settings(str(tmp_path), unique_id=bytes.fromhex("0011223344556677"), kind=kind)
        p = P.Portal(s, network.WLAN(network.STA_IF), network.WLAN(network.AP_IF), model=model,
                     default_core_url=core.url, kind=kind)
        p.start()
        html = p.handle("GET", "/", b"")[2].decode()
        assert name in html.lower() and tower not in html.lower()
        body = p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))[2].decode()
        assert core.claims[-1]["kind"] == kind and core.claims[-1]["device_id"] == kind + "-223344556677"
        assert p.done and name in body.lower() and tower not in body.lower()
    finally:
        network.simulate(None)


def test_a_kind_the_core_does_not_accept_yet_is_invalid_request(tmp_path, core):
    network.simulate({"home": "secret"})
    try:
        core.kinds = {"tower"}                       # a Core from before step 7
        s = Settings(str(tmp_path), unique_id=bytes.fromhex("0011223344556677"), kind="probes")
        p = P.Portal(s, network.WLAN(network.STA_IF), network.WLAN(network.AP_IF), model="probes-sump-v1",
                     default_core_url=core.url, kind="probes")
        p.start()
        p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))
        assert p.error == "invalid_request" and "GOOD1234" in core.codes      # the code is not spent
    finally:
        network.simulate(None)


def test_the_clock_is_set_before_the_claim(setup, core):
    """HTTPS checks the certificate dates against the clock: NTP first, then the claim"""
    p, *_ = setup
    order = []
    p.sync_time = lambda: order.append("ntp")
    real = p.request
    p.request = lambda *a, **k: (order.append("claim"), real(*a, **k))[1]
    p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))
    assert order == ["ntp", "claim"] and p.done


def test_certificate_not_verified_is_tls_failed(setup):
    p, s, *_ = setup

    def refuse(*a, **k):
        raise P.http_client.TLSError("the server certificate for core did not verify")
    p.request = refuse
    body = p.handle("POST", "/setup", form(ssid="home", password="secret", code="GOOD1234"))[2].decode()
    assert p.error == "tls_failed" and portal_text.TEXT["errors"]["tls_failed"] in body and not s.configured()
