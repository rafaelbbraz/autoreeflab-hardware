# main.py — entry point on the Raspberry Pi Pico W (MicroPython). Copy it together with the arl/ folder.
# Without config_local.py (a tower straight from the box) the Pico is a STANDALONE tower: setup portal on its own
# access point the first time, then it runs its schedules and talks to the Core over HTTPS (arl/standalone.py).
# config_local.py is optional: INSTRUMENT ("tower" | "alerts" for the power box alerts Pico) and CORE_URL (default
# Core address shown in the portal). A CA certificate in DER as ca.der makes the HTTPS client verify the Core.
try:
    import config_local as L
except ImportError:
    L = None


def alerts(L):
    """T210: the power box alerts Pico W (arl/alerts.py): reads the signals and sends them to the cloud over the
    home Wi-Fi."""
    import network
    from machine import Pin, WDT, UART
    from arl import clock
    from arl.alerts import Alerter
    from arl.alerts_net import to_cloud, connect_wifi
    from arl.alerts_config import Alerts as C
    from arl.drs_modbus import DRS
    pins = {p: Pin(p, Pin.IN) for p, _ in C.SIGNALS.values()}        # external 2.2 kΩ pull-up (T171)
    wlan = network.WLAN(network.STA_IF); wlan.active(True)
    connect_wifi(wlan, L.WIFI_SSID, L.WIFI_PASSWORD, clock.now, clock.since, clock.sleep)
    cloud = to_cloud(L.CLOUD_URL, L.CLOUD_TOKEN, C.DEV)
    al = Alerter(C, read=lambda p: pins[p].value(), to_cloud=cloud,
                 battery=DRS(UART(C.RS485_UART, C.RS485_BAUD, tx=Pin(C.RS485_TX), rx=Pin(C.RS485_RX), timeout=10),
                             None if C.RS485_DIR is None else Pin(C.RS485_DIR, Pin.OUT, value=0), sleep=clock.sleep).read)    # T218
    wdt = WDT(timeout=C.WDT_MS)
    print("AutoReefLab alerts: reading", ", ".join(C.SIGNALS))
    last_join = clock.now()
    while True:
        t0 = clock.now()
        if not wlan.isconnected() and clock.since(last_join) >= 30000:
            wlan.connect(L.WIFI_SSID, L.WIFI_PASSWORD)     # no waiting here (watchdog); the Alerter resends every RESEND_MS
            last_join = clock.now()
        al.step()
        wdt.feed()
        clock.sleep(C.READ_MS - clock.since(t0))


def standalone(L):
    from machine import Pin
    from arl import startup, http_client
    from arl.hal_pico import HalPico
    from arl.standalone import Standalone
    cfg = startup.config(getattr(L, "INSTRUMENT", "tower"))
    try:
        with open("ca.der", "rb") as f:
            http_client.set_ca(f.read())
    except OSError:
        pass
    pin = getattr(cfg, "PIN_RESET_BUTTON", None)
    button = Pin(pin, Pin.IN, Pin.PULL_UP).value if pin is not None else None
    app = Standalone(cfg, HalPico(cfg), button_read=button, default_core_url=getattr(L, "CORE_URL", None))
    print("AutoReefLab", app.settings.device_id, app.mode, app.core.boot)
    app.run()


if L is not None and getattr(L, "INSTRUMENT", "") == "alerts":
    alerts(L)
else:
    standalone(L)
