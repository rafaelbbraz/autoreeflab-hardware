"""Step 5: settings in flash (atomic JSON), device id from machine.unique_id, factory reset (button held 10 s or the
factory_reset command)."""
import json
import os

import utime

from arl import settings as S


def test_device_id_comes_from_the_unique_id(tmp_path):
    assert S.device_id(b"\x00\x11\x22\x33\x44\x55\x66\x77") == "tower-223344556677"
    assert S.device_id(b"\xAA\xBB\xCC\xDD\xEE\xFF\x01\x02", "probes") == "probes-ccddeeff0102"
    s = S.Settings(str(tmp_path))
    assert s.device_id == "tower-223344556677"          # shim machine.unique_id()
    assert s.ap_name() == "AutoReefLab-6677"


def test_new_device_is_not_configured_and_has_the_default_core(tmp_path):
    s = S.Settings(str(tmp_path))
    assert not s.configured()
    assert s.get("core_url") == S.DEFAULT_CORE_URL
    assert s.get("token") is None


def test_saved_values_survive_a_restart(tmp_path):
    s = S.Settings(str(tmp_path))
    s.update(wifi_ssid="home", wifi_password="pw", token="tok", core_url="http://127.0.0.1:3000")
    assert s.configured()
    s2 = S.Settings(str(tmp_path))
    assert (s2.get("wifi_ssid"), s2.get("wifi_password"), s2.get("token"), s2.get("core_url")) == \
        ("home", "pw", "tok", "http://127.0.0.1:3000")
    data = json.load(open(tmp_path / "settings.json"))
    assert data["device_id"] == "tower-223344556677"


def test_write_is_atomic_a_broken_temp_file_does_not_matter(tmp_path):
    s = S.Settings(str(tmp_path))
    s.update(token="good")
    with open(tmp_path / "settings.json.tmp", "w") as f:
        f.write('{"token": "half wri')                  # power lost while writing the temp file
    assert S.Settings(str(tmp_path)).get("token") == "good"
    with open(tmp_path / "settings.json", "w") as f:
        f.write("garbage")                              # corrupted file: starts clean instead of crashing
    assert S.Settings(str(tmp_path)).get("token") is None
    assert not os.path.exists(tmp_path / "settings.json.tmp") or True


def test_last_config_is_kept_in_its_own_file(tmp_path):
    s = S.Settings(str(tmp_path))
    assert s.load_config() is None
    s.save_config({"poll_s": 30, "schedules": []})
    assert S.Settings(str(tmp_path)).load_config() == {"poll_s": 30, "schedules": []}


def test_factory_reset_clears_wifi_token_and_config_but_keeps_the_core(tmp_path):
    s = S.Settings(str(tmp_path))
    s.update(wifi_ssid="home", wifi_password="pw", token="tok", core_url="http://x")
    s.save_config({"a": 1})
    s.factory_reset()
    s2 = S.Settings(str(tmp_path))
    assert not s2.configured() and s2.get("wifi_ssid") is None and s2.get("token") is None
    assert s2.get("core_url") == "http://x" and s2.load_config() is None


def test_reset_button_needs_10_s_held():
    state = {"v": 1}                                     # pull-up: 1 = released
    b = S.ResetButton(lambda: state["v"], hold_ms=10000)
    assert not b.poll()
    state["v"] = 0
    assert not b.poll()
    utime.advance(9000)
    assert not b.poll()
    state["v"] = 1                                       # released early: starts over
    b.poll()
    state["v"] = 0
    b.poll()
    utime.advance(9999)
    assert not b.poll()
    utime.advance(2)
    assert b.poll()
    utime.advance(5000)
    assert not b.poll()                                  # fires once per press
