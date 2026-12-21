# power_box_config.py — the power box Pico W (C8, T186/T207/T209/T218): a standalone device like the tower (kind
# "power-box"): setup portal + claim, then its alerts and battery readings go to the Core as contract events.
# Hardware (cad/c8_energia/LEIAME.md and modelo/LEIAME.md): 4 × Finder 38.81 (DIN-rail solid state relay, output
# 6 A / 24 V DC, drop ≤ 0.4 V) with the outputs (terminal 13) on GP2–GP5, common (14) on GND, 2.2 kΩ pull-up to 3.3 V
# (1.5 mA ≥ the 1 mA minimum of the 38.81). Output conducting = pin at 0; output open = pin at 1 (pull-up).
# What drives each 38.81 (and so the level that means "alarm"):
#   AC_OK    : DRS-480-24 "AC fail" contact, closed with mains ("ON: AC OK") → 38.81 conducts → 0 = normal, 1 = MAINS FAILURE
#   BAT_OK   : DRS "Battery low" contact, closed with a good battery ("ON: Battery OK") → 0 = normal, 1 = BATTERY LOW
#   RELAY_ON : in parallel with the 38.51 coil (loop closed = coil energized) → 0 = normal, 1 = RELAY CUT
#   SUPPLY_STOPPED (T223): dry contact Alarm1 of the DRDN40 (30 V / 1 A), closed while input 1 (DRS) is good
#   LEAK     : on the NC contact (11-12) of the 72.01, which closes when a sensor gets wet (or the 72.01 loses power)
#              → 0 = LEAK, 1 = normal (the only one that is an alarm at 0)
# Pins: ESTIMATED until the board (GP2–GP6 free on the Pico W; GP0/1 stay for the debug UART).
# T218/T219: the battery charge comes from the DRS-480 over Modbus RTU (arl/drs_modbus.py) through the isolated
# Waveshare TTL TO RS485 (B) converter on the rail (3.3–5 V, terminals VCC GND TXD RXD, no direction pin: it turns
# around by itself) on UART1 (GP8 = TX → converter RXD, GP9 = RX ← TXD), 115 200 8N1 (DRS manual, T216). Pins
# ESTIMATED until the board.
# No I²C here (GP4/GP5 are signals): I2C_ID = None makes the Pico HAL skip the bus. The leak is one of the SIGNALS,
# not a leak loop (PIN_LEAK = None): it is reported, it does not switch anything off (there is nothing to switch).


class PowerBox:
    DEV = "power-box"
    MODEL = "power-box-v1"
    CELLS = ()
    ACTIONS = ("stop", "state")
    READ_CHANNELS = ()
    CELL_SENSORS = ()
    PH_ONLY_IN = None
    CHANNELS = {}
    PUMPS_PER_CELL = 1
    # name: (pin, level that is an alarm)
    SIGNALS = {
        "mains_failure": (2, 1),
        "battery_low": (3, 1),
        "relay_cut": (4, 1),
        "leak": (5, 0),
        "supply_stopped": (6, 1),  # T223: "DC OK" contact of input 1 (DRS) of the Mean Well DRDN40-24, dry, on GP6 with
                                   # the pull-up: closed = the DRS delivers (0); open = the DRS stopped and the battery took over directly (1)
    }
    READ_MS = 100                  # the pins are read once per standalone loop turn (LOOP_MS = 100 ms when idle)
    STEADY = 3                     # 3 equal readings in a row (300 ms) to accept a change: removes bounce
    RESEND_MS = 5000               # Alerter: the journal accepts at once, so this only matters if recording ever fails
    BATTERY_MS = 60000             # default battery reading interval (the Core config `read_every_s` overrides it)
    RS485_UART = 1
    RS485_TX, RS485_RX = 8, 9
    RS485_DIR = None               # T219: the converter picks the direction by itself
    RS485_BAUD = 115200

    I2C_ID = None                  # no I²C bus on this board
    PIN_ONEWIRE = None
    DS18B20_ROM = {}
    PIN_LEAK = None
    LEAK_OPEN = 1
    PIN_DOCK = None
    REQUIRES_DOCK = False
    PIN_STIRRER = {}
    PIN_STATUS_LED = 16            # ESTIMATED (as on the tower board, D5)
    PIN_RESET_BUTTON = 17          # ESTIMATED: factory reset, held RESET_HOLD_MS (as on the tower)
    RESET_HOLD_MS = 10000

    WDT_MS = 8000
    PERIOD_MS = 20
