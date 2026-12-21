# fluorometer_config.py — C6 fluorometer (ammonia by OPA and chlorophyll a): 5 minis, Hellma 176.766-QS quartz cuvette.
# Follows the model ../../../cad/c6_fluorescencia/modelo/LEIAME.md (round C6b, 2026-12-05):
#  - its own board A: ADS1220 (SPI) reads 2 OPT101 and 2 current sources light one LED at a time;
#  - UV LED 365 nm (Roithner XSL-365-5E) + detector behind the 420/10 → channel "opa" (ammonia; Holmes et al. 1999);
#  - blue LED 437 nm (Roithner LED430-01) + detector behind the RG665  → channel "chl" (chlorophyll; Welschmeyer 1994);
#    the ruby sphere adds a fixed signal to "chl": it comes out with the blank and tracks the drift;
#  - 3 Pololu DRV8833 #2130 wired straight to the Pico W (no MCP23017): 5 minis, 1 spare channel;
#  - no temperature sensor and no leak loop in the model (temperature comes from the C4 probes).
# PINS: the model does not fix the board A pinout yet. The GPIOs below are a PROPOSAL consistent with the RP2040
# (SPI0 on GP16–19, Pico W datasheet, "Pinout"); check when the board is drawn.
# Dose by VOLUME (contract: on the fluorometer, `volume_uL`), by time with the calibrated flow of each mini.


class Fluorometer:
    DEV = "fluorometer"
    MODEL = "fluorometer-v1"
    CELLS = ()
    ACTIONS = ("dose", "rinse", "drain", "read", "purge", "stop", "state")
    READ_CHANNELS = ("opa", "chl")
    CELL_SENSORS = ()
    PH_ONLY_IN = None
    # channel: (name, cell, type), in panel order (left → right, LEIAME C6b). There is one cuvette (cell None).
    CHANNELS = {1: ("waste", None, "waste"), 2: ("sample", None, "sample"), 3: ("OPA", None, "reagent"),
                4: ("ammonium standard", None, "reagent"), 5: ("RO", None, "ro")}
    PUMPS_PER_CELL = 1             # one cuvette: one pump at a time
    SAMPLE = {None: 2}
    RO = {None: 5}
    WASTE = {None: 1}

    # reading: (LED that lights, ADS1220 input with the OPT101 of that filter)
    METHODS = {"opa": ("uv", 0), "chl": ("blue", 1)}

    I2C_ID, PIN_SDA, PIN_SCL, I2C_FREQ = 0, 4, 5, 100000    # free (nothing on I²C in this instrument)
    MCP23017 = ()
    TCA9548A = None
    PINS_MINI = {1: (0, 1), 2: (2, 3), 3: (6, 7), 4: (8, 9), 5: (10, 11)}   # IN1/IN2 of each DRV8833 (PROPOSAL)
    SPI_ID, PIN_SCK, PIN_MOSI, PIN_MISO = 0, 18, 19, 16
    PIN_CS, PIN_DRDY = 17, 20
    ADS1220_VREF_V = 3.3           # VREF = AVDD of board A (3.3 V: ESTIMATED until the board exists)
    PIN_LED = {"uv": 21, "blue": 22}   # enables the current source of each LED (PROPOSAL)
    PIN_STATUS_LED = 14            # PROPOSAL (GP16/17 are SPI0 MISO/CS here)
    PIN_RESET_BUTTON = 15          # PROPOSAL: factory reset (change Wi-Fi / resell), held RESET_HOLD_MS
    PIN_ONEWIRE = None
    DS18B20_ROM = {}
    PIN_LEAK = None
    LEAK_OPEN = 1
    PIN_DOCK = None
    REQUIRES_DOCK = False
    PIN_STIRRER = {}

    WDT_MS = 8000
    PERIOD_MS = 20
    # C6d (2026-12-06): channel 5 (RO) pulls from the lab RO line, like the tower; only OPA and standard sit in vials (outer cradle)
    UL_S = {1: 12.0, 2: 12.0, 3: 12.0, 4: 12.0, 5: 12.0}   # µL/s of each mini (calibrate; default UL_S of monitor-diy/firmware_pico)
    MAX_TIME_S = {"sample": 600, "ro": 600, "waste": 900, "reagent": 60}
    TIME_FACTOR = 1.0              # the timed dose IS the predicted time; the limit sits in MAX_TIME_S
    TIME_MARGIN_S = 2
    MAX_VOLUME_UL = 3000           # 220 µL cuvette + manifold and lines (ESTIMATED); the excess leaves through the waste
    RINSE_UL = 2000
    DRAIN_S = 300
    LED_READ_MS = 200              # LED lit and stable before the ADS1220 trigger
