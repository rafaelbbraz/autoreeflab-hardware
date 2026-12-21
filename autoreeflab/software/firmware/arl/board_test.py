# board_test.py — bench stage 2 (D5, 2026-12-20): the WHOLE crown circuit wired on the table, before printing and
# assembling the tower (the 5 boards of monitor-diy/torre_dupla/placas.html, bus, minis, scales, sensors).
# Checks, in order: main I²C bus addresses, the 2 TCA9548A channels (scale + color sensor of each cell), each mini in
# both directions, the 2 scales (raw reading: not calibrated yet), the 2 DS18B20, the status LED (the 3 patterns) and
# the leak and dock loops.
#
# On the Pico (REPL, with the arl/ folder and a config_local.py with INSTRUMENT = "tower"):
#     from arl import board_test
#     board_test.on_pico()
# The minis spin ~0.3 s each way: leave them loose (no tubing) or with water. The DPS-150 feeds the 12 V with a 0.5 A
# limit and shows the current of each mini (note the ones above ~60 mA: heavy motor).
from arl import status_led


def run(hal, cfg, scan, scan_channel, sleep, log=print, spin_ms=300, led_ms=2000):
    """scan() → main bus addresses; scan_channel(cell) → addresses behind the TCA on the cell's channel.
    Returns the list of failures (empty = all good)."""
    failures = []

    def ok(cond, msg):
        log(("ok     " if cond else "FAIL   ") + msg)
        if not cond:
            failures.append(msg)

    log("== 1. Main I²C")
    found = set(scan())
    for i, a in enumerate(cfg.MCP23017):
        ok(a in found, "MCP23017 0x%02X (pair board U%d)" % (a, i + 1))
    ok(cfg.TCA9548A in found, "TCA9548A 0x%02X (main board)" % cfg.TCA9548A)
    for name, a in (("EZO-pH", cfg.EZO_PH), ("EZO-EC", cfg.EZO_EC)):
        ok(a in found, "%s 0x%02X (on B2 of U4)" % (name, a))

    log("== 2. TCA9548A channels")
    for cell in cfg.CELLS:
        a = set(scan_channel(cell))
        ok(cfg.NAU7802 in a, "cell %s: NAU7802 scale 0x%02X (channel %d)" % (cell, cfg.NAU7802, cfg.TCA_CHANNEL[cell]))
        ok(cfg.AS7341 in a, "cell %s: AS7341 color sensor 0x%02X" % (cell, cfg.AS7341))

    log("== 3. Minis (forward and reverse)")
    for k in sorted(cfg.CHANNELS):
        try:
            for direction in (1, -1):
                hal.pump(k, direction)
                sleep(spin_ms)
                hal.pump(k, 0)
                sleep(100)
            log("spun   mini %2d (%s): check that it spun both ways" % (k, cfg.CHANNELS[k][0]))
        except Exception as e:
            ok(False, "mini %d (%s): %s" % (k, cfg.CHANNELS[k][0], e))
        finally:
            hal.pump(k, 0)

    log("== 4. Scales (raw reading, before the stage 6 calibration)")
    for cell in cfg.CELLS:
        try:
            nau = getattr(hal, "_nau", None)
            v = nau(cell).mean(4) if nau else hal.mass_g(cell)
            ok(True, "cell %s: scale reads (%s)" % (cell, v))
        except Exception as e:
            ok(False, "cell %s: scale: %s" % (cell, e))

    log("== 5. Temperature (DS18B20)")
    for cell in cfg.CELLS:
        try:
            t = hal.temperature_C(cell)
            ok(5 < t < 45, "cell %s: %.1f °C" % (cell, t))
        except Exception as e:
            ok(False, "cell %s: DS18B20: %s" % (cell, e))

    log("== 6. Status LED: steady, slow blink, fast blink (%d s each)" % (led_ms // 1000))
    for safe, busy in ((False, False), (False, True), (True, False)):
        t = 0
        while t < led_ms:
            hal.status_led(status_led.pattern(safe, busy, t))
            sleep(50)
            t += 50
    hal.status_led(True)

    log("== 7. Loops")
    ok(not hal.leak(), "leak: loop closed (open the loop and run again: it must FAIL)")
    ok(bool(hal.dock()), "dock: tower docked (magnet on the reed; move the magnet away and run again: it must FAIL)")

    hal.all_off()
    log("== %s" % ("ALL GOOD" if not failures else "%d FAILURE(S)" % len(failures)))
    return failures


def on_pico():
    import utime
    from arl import startup
    from arl.hal_pico import HalPico
    cfg = startup.config("tower")
    hal = HalPico(cfg)

    def scan_channel(cell):
        hal._sel(cell)()
        return hal.i2c.scan()

    return run(hal, cfg, hal.i2c.scan, scan_channel, utime.sleep_ms)
