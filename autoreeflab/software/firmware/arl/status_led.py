# status_led.py — D5 (2026-12-19): the status LED behind the smoked glass at the front of the crown (the tower has no
# screen of its own). One LED, four patterns readable from a distance:
#   steady on            = ready (idle, no alarm)
#   slow blink (1 s)     = working (a command running: dose, rinse, read…)
#   fast blink (0.2 s)   = safe state or alarm (leak…)
#   slow double blink    = setup mode (access point AutoReefLab-XXXX open, waiting for the phone): two 150 ms flashes
#                          every 2 s
SLOW_MS = 1000
FAST_MS = 200
SETUP_PERIOD_MS, SETUP_FLASH_MS = 2000, 150


def pattern(safe, busy, t_ms, setup=False):
    """True = LED on at this instant."""
    if safe:
        return (t_ms // FAST_MS) % 2 == 0
    if setup:
        t = t_ms % SETUP_PERIOD_MS
        return t < SETUP_FLASH_MS or 2 * SETUP_FLASH_MS <= t < 3 * SETUP_FLASH_MS
    if busy:
        return (t_ms // SLOW_MS) % 2 == 0
    return True
