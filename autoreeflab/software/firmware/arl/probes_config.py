# probes_config.py — sump probes: pH, ORP and temperature. Read only: no pump, no cell.
# Hardware: cad/c4_eletroquimica/modelo/LEIAME.md (C4): Pico W + 3 isolated ISCCB-2 with EZO-pH, EZO-ORP and EZO-RTD
# (Micro PT-1000 probe, no stainless steel). Factory default addresses (Atlas Scientific, "I2C mode"): pH 0x63, ORP 0x62,
# RTD 0x66. Pico pins follow the tower pattern (GP4/GP5 I2C0): ESTIMATED until the board exists.


class Probes:
    DEV = "probes"
    MODEL = "probes-sump-v1"
    CELLS = ()
    ACTIONS = ("read", "stop", "state")
    READ_CHANNELS = ("ph", "orp", "temperature")
    CELL_SENSORS = ()
    PH_ONLY_IN = None
    CHANNELS = {}
    PUMPS_PER_CELL = 1

    I2C_ID, PIN_SDA, PIN_SCL, I2C_FREQ = 0, 4, 5, 100000
    PIN_ONEWIRE = None             # no 1-Wire: temperature comes from the EZO-RTD (PT-1000), as in model C4
    DS18B20_ROM = {}
    PIN_LEAK = None                # model C4 has no leak loop (probes only, no pump); with the pin floating the pull-up would read a leak
    LEAK_OPEN = 1
    PIN_DOCK = None
    REQUIRES_DOCK = False
    PIN_STIRRER = {}
    EZO_PH = 0x63
    EZO_ORP = 0x62
    EZO_RTD = 0x66                 # Atlas EZO-RTD, default address 102 (0x66)

    WDT_MS = 8000
    PERIOD_MS = 20
    PH_E0_MV = 0.0
