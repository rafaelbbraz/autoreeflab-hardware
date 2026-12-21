# main.py — entry point on the Raspberry Pi Pico W (MicroPython). Copy it together with the arl/ folder and ca.der.
# Every Pico W device is STANDALONE (arl/standalone.py): setup portal on its own access point the first time, then it
# does its work and talks to the Core over HTTPS. Without config_local.py the Pico is a tower (straight from the box).
# config_local.py is optional: INSTRUMENT ("tower" | "probes" | "fluorometer" | "power-box") and CORE_URL (default
# Core address shown in the portal).
# ca.der (root of the flash) is the CA bundle HTTPS trusts (ISRG Root X1 + Amazon Root CA 1, DER): without it every
# HTTPS call fails closed (http_client.TLSError); plain http:// (a Core on the local network) still works.
try:
    import config_local as L
except ImportError:
    L = None


def standalone(L):
    from machine import Pin
    from arl import startup, http_client
    from arl.hal_pico import HalPico
    from arl.standalone import Standalone
    cfg = startup.config(getattr(L, "INSTRUMENT", "tower"))
    try:
        print("AutoReefLab CA bundle:", http_client.load_ca(), "roots")
    except (OSError, ValueError) as e:
        print("AutoReefLab: no CA bundle (%s): HTTPS refused" % e)
    pin = getattr(cfg, "PIN_RESET_BUTTON", None)
    button = Pin(pin, Pin.IN, Pin.PULL_UP).value if pin is not None else None
    app = Standalone(cfg, HalPico(cfg), button_read=button, default_core_url=getattr(L, "CORE_URL", None))
    print("AutoReefLab", app.settings.device_id, app.mode, app.core.boot)
    app.run()


standalone(L)
