#!/usr/bin/env python3
"""Runs the standalone firmware on the PC (CPython) with the FAKE HAL (seawater chemistry): one process plays a whole
tower — setup portal on a local port, then normal mode talking to a real Core over HTTP(S).

    ../.venv/bin/python pc.py --setup --core-url http://127.0.0.1:3000 --portal-port 8080 --fast

Prints (one line each, flushed): "DEVICE <device_id>", "PORTAL <port>" when the setup portal listens, "MODE setup" /
"MODE normal" on every mode change. Settings, journal and run file live in --data-dir (kept between runs)."""
import argparse
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "shims"), HERE]

import network  # noqa: E402  (shims/network.py)
import ntptime  # noqa: E402  (shims/ntptime.py)
from arl import startup  # noqa: E402
from arl.hal_fake import HalFake  # noqa: E402
from arl.settings import Settings  # noqa: E402
from arl.standalone import Standalone  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser(description="AutoReefLab standalone firmware on the PC (fake HAL)")
    p.add_argument("--instrument", default="tower", choices=["tower", "probes", "fluorometer"])
    p.add_argument("--standalone", action="store_true", help="kept for scripts: standalone is the only mode")
    p.add_argument("--setup", action="store_true", help="factory reset first: start in setup mode")
    p.add_argument("--core-url", default=None, help="Core address (default for the portal; saved on claim)")
    p.add_argument("--portal-port", type=int, default=8080, help="setup portal port (0 = the system picks one)")
    p.add_argument("--data-dir", default=os.path.join(tempfile.gettempdir(), "autoreeflab-pc"),
                   help="flash folder: settings.json, config.json, journal/, run.json")
    p.add_argument("--unique-id", default="0011223344556677", help="hex of machine.unique_id (device id)")
    p.add_argument("--fake-wifi", action="append", default=[], metavar="SSID:PASSWORD",
                   help="networks around (scan list; wrong password fails). Default: any network connects")
    p.add_argument("--no-ntp", action="store_true", help="NTP never answers (the time comes from the Core only)")
    p.add_argument("--fast", action="store_true", help="short rinse, settling and draining (test)")
    p.add_argument("--seed", type=int, default=7, help="fake HAL noise seed")
    a = p.parse_args(argv)
    os.makedirs(a.data_dir, exist_ok=True)
    if a.fake_wifi:
        network.simulate(dict(n.split(":", 1) if ":" in n else (n, "") for n in a.fake_wifi))
    if a.no_ntp:
        ntptime.fail = True
    uid = bytes.fromhex(a.unique_id)
    cfg = startup.config(a.instrument)
    if a.fast:
        cfg.RINSE_STIR_S, cfg.DRAIN_STALL_S, cfg.SETTLE_MS = 1, 2, 150
    s = Settings(a.data_dir, unique_id=uid, kind=cfg.DEV)
    if a.setup:
        s.factory_reset()
        for name in os.listdir(os.path.join(a.data_dir, "journal")) if os.path.isdir(os.path.join(a.data_dir, "journal")) else []:
            os.remove(os.path.join(a.data_dir, "journal", name))
        if os.path.exists(os.path.join(a.data_dir, "run.json")):
            os.remove(os.path.join(a.data_dir, "run.json"))
    if a.core_url:
        s.update(core_url=a.core_url)
    app = Standalone(cfg, HalFake(cfg, seed=a.seed), root=a.data_dir, portal_port=a.portal_port,
                     portal_host="127.0.0.1", default_core_url=a.core_url, unique_id=uid, reboot=lambda: None,
                     timesync=None)
    print("DEVICE", app.settings.device_id, flush=True)
    mode = None
    try:
        while True:
            if app.mode != mode:
                mode = app.mode
                if mode == "setup":
                    print("PORTAL", app.server.real_port(), flush=True)
                print("MODE", mode, flush=True)
            app.step()
    except KeyboardInterrupt:
        pass
    finally:
        app.close()


if __name__ == "__main__":
    main()
