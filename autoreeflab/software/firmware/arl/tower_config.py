# tower_config.py — dual tower D6 (cells t and c, 30 minis in 8 cassettes, 20 drawers). Pins, addresses and limits.
# D6 = D5 + channel 30: the ARL-P1 mixed standard (500 mL external bottle, mini at K8 j = 0) for the tower's own color
# curves (STANDARDS_PROPOSAL.md, contract 2.1).
#
# Sources:
#  - channels, cell, name: contract/schemas/tower.map.json (generated from monitor-diy/torre_dupla/modelo/torre.scad, D4).
#    tests/test_config.py checks that CHANNELS here equals the contract map;
#  - Pico W pins: monitor-diy/circuito_simples/LEIAME.md (round 18: GP4/GP5 I2C0, GP6 1-Wire, GP7 leak (D5: GP10),
#    GP10 chamber stirrer, GP15 dock reed);
#  - dual tower I2C: monitor-diy/torre_dupla/VERSOES.md (D3): 4 MCP23017 at 0x20–0x23 and EZO-pH/EC on the main bus;
#    TCA9548A at 0x70 with channel 0 = cell T (AS7341 + NAU7802) and channel 1 = cell C;
#  - fixed addresses: AS7341 0x39 (ams DS000504), NAU7802 0x2A (Nuvoton NAU7802 datasheet), TCA9548A 0x70–0x77 (TI
#    SCPS207), MCP23017 0x20–0x27 (Microchip DS20001952), EZO-pH 0x63 and EZO-EC 0x64 (Atlas Scientific, factory default).
# Whatever has no source is marked ESTIMATED.


class Tower:
    DEV = "tower"
    MODEL = "dual-tower-D6"
    CELLS = ("t", "c")
    ACTIONS = ("dose", "rinse", "stir", "drain", "read", "rotate", "purge", "stop", "state")
    READ_CHANNELS = ("ph", "temperature", "mass", "as7341", "ec")    # channels of `read`
    CELL_SENSORS = ("ph", "temperature", "mass", "as7341")           # require `cell`; ph only on t
    PH_ONLY_IN = "t"
    AS7341_LED_MS = 50             # white LED on this long before the AS7341 integrates (warm-up; ESTIMATED)
    N_DRAWERS = 20

    # channel: (name, cell, type). Type: sample, ro, waste, hcl, tris, reagent, standard. Same as tower.map.json.
    CHANNELS = {
        1: ("sample T", "t", "sample"), 2: ("RO T", "t", "ro"), 3: ("waste T", "t", "waste"),
        4: ("HCl → T", "t", "hcl"), 5: ("KH IND", "t", "reagent"), 6: ("KH TIT", "t", "reagent"),
        7: ("Ca 1", "t", "reagent"), 8: ("Ca 2", "t", "reagent"), 9: ("Mg A", "t", "reagent"),
        10: ("Mg B", "t", "reagent"), 11: ("Mg TIT", "t", "reagent"), 12: ("HCl → C", "c", "hcl"),
        13: ("sample C", "c", "sample"), 14: ("RO C", "c", "ro"), 15: ("waste C", "c", "waste"),
        16: ("PO4 A", "c", "reagent"), 17: ("PO4 B", "c", "reagent"), 18: ("NO3 A", "c", "reagent"),
        19: ("NO3 B", "c", "reagent"), 20: ("NO3 C", "c", "reagent"), 21: ("K-1", "c", "reagent"),
        22: ("K-2", "c", "reagent"), 23: ("K-3", "c", "reagent"), 24: ("IODINE", "c", "reagent"),
        25: ("Si 1a", "c", "reagent"), 26: ("Si 1b", "c", "reagent"), 27: ("Si 2", "c", "reagent"),
        28: ("Si RED", "c", "reagent"), 29: ("Tris", "t", "tris"), 30: ("standard C", "c", "standard"),
    }
    PUMPS_PER_CELL = 1             # tower.map.json "pumps_per_cell": never 2 pumps on the same cell
    SAMPLE = {"t": 1, "c": 13}
    RO = {"t": 2, "c": 14}
    WASTE = {"t": 3, "c": 15}
    HCL = {"t": 4, "c": 12}
    STANDARD = {"c": 30}           # ARL-P1: only cell c has one (channel 30 never doses on t: it belongs to c)

    # ------------------------------------------------------------------ pins (Pico W, GPx numbering)
    I2C_ID, PIN_SDA, PIN_SCL, I2C_FREQ = 0, 4, 5, 100000   # 100 kHz: ~20–30 cm cable to the boards
    PIN_ONEWIRE = 9                # 2 × DS18B20 (one per cell) on the same wire. D5: GP6 → GP9 (GP6 is trapped between the TCA pins on the main board)
    DS18B20_ROM = {"t": None, "c": None}   # 64-bit ROM code of each cell (hex); None = scan order, ESTIMATED
    PIN_LEAK = 10                  # NC loop in series (doc 04 §1); pull-up: loop open = 1 = leak. D5: GP7 → GP10 (main board)
    LEAK_OPEN = 1
    PIN_DOCK = 11                  # turntable reed; pull-up: 0 = tower docked (REQUIREMENTS G4). D5: GP15 → GP11
    DOCK_OK = 0
    REQUIRES_DOCK = True           # does not dose nor weigh out of the dock
    PIN_STATUS_LED = 16            # D5: LED behind the smoked front glass (instead of a screen; patterns in arl/status_led.py)
    PIN_STIRRER = {"t": 14, "c": 15}        # D5: GP14 and GP15 side by side, to the 2 AO3400 on the main board (before GP10 and GP22)
    STIR_PWM_HZ = 200
    RPM_MAX = 1500                 # contract rpm → duty = rpm / RPM_MAX (25 mm fan; ESTIMATED)
    PIN_RESET_BUTTON = 17          # factory reset push button to GND (pull-up), held RESET_HOLD_MS. ESTIMATED: free GPIO
    RESET_HOLD_MS = 10000          # STANDALONE.md journey 6
    PIN_ROTATION = None            # the tower is turned by hand (lazy susan + ball detent): no rotation motor

    # ------------------------------------------------------------------ I2C
    MCP23017 = (0x20, 0x21, 0x22, 0x23)     # U1–U4: one pair board each (2 cassettes, 8 minis; see BOARD_OF_CASSETTE)
    TCA9548A = 0x70
    TCA_CHANNEL = {"t": 0, "c": 7}  # D5: channel 7 (SD7/SC7 sit right above the cell C NAU7802 on the main board; before 1)
    AS7341 = 0x39                  # behind the TCA9548A
    NAU7802 = 0x2A                 # behind the TCA9548A
    EZO_PH = 0x63                  # cell t
    EZO_EC = 0x64                  # flow cell on the sample line (only one)

    # ------------------------------------------------------------------ watchers and interlocks
    WDT_MS = 8000                  # RP2040: maximum 8388 ms (MicroPython machine.WDT, rp2 port)
    PERIOD_MS = 20                 # main loop / watch step during an action
    MAX_MASS_G = 40.0              # maximum cell content (ESTIMATED: check against the chamber vial)
    # maximum time of ONE pump running nonstop, per type (s). The minis give ~12 µL/s (monitor-diy/firmware_pico,
    # default UL_S, ESTIMATED until the bench): 8 g of sample take ~11 min.
    NOMINAL_FLOW_G_S = {"sample": 0.012, "ro": 0.012, "waste": 0.012, "hcl": 0.012, "tris": 0.012, "reagent": 0.012,
                        "standard": 0.012}
    # standard: the largest curve point is 2.0 g (~170 s at the nominal flow)
    MAX_TIME_S = {"sample": 1200, "ro": 1200, "waste": 2400, "hcl": 600, "tris": 1200, "reagent": 120, "standard": 300}
    # largest single dose per type (refused above it, nothing switches on): a wrong protocol must not empty the 500 mL
    # standard bottle into the cell (points are 0.25–2.0 g; ESTIMATED margin)
    MAX_DOSE_G = {"standard": 2.5}
    TIME_FACTOR = 3.0              # per dose: at most 3 × the time predicted by the nominal flow + TIME_MARGIN_S
    TIME_MARGIN_S = 10

    # ------------------------------------------------------------------ gravimetric dose (monitor-diy/firmware_pico)
    OPEN_FRACTION = 0.8            # continuous up to 80 % of the target, then pulses reading the scale
    PULSE_MS = 80                  # longest fine-dose pulse; shorter when the measured flow is fast (actions._pulse_ms)
    PULSE_MIN_MS = 5
    SETTLE_MS = 400                # the drop falls and the scale settles (stirrer stopped)
    MAX_PULSES = 60
    DOSE_TOL_G = 0.005             # dose tolerance: max(DOSE_TOL_G, DOSE_TOL_REL × target) (ESTIMATED)
    DOSE_TOL_REL = 0.05
    DOSE_TOL_MIN_G = 0.002         # tightest tolerance a command may ask: a few scale counts (NAU7802 + TAL221 100 g)
    G_PER_ML = 1.0                 # seawater ~1.025; the protocol speaks mL when draining (ESTIMATED)

    # ------------------------------------------------------------------ other actions (ESTIMATED)
    RINSE_G = 10.0                 # water of each rinse cycle
    RINSE_STIR_S = 10
    RINSE_RPM = 600
    PURGE_G = 2.0                  # sample pulled and discarded per purge
    PURGE_G_OF = {"standard": 0.5}  # per channel type, when not PURGE_G: the standard line (PTFE 1/16") spends 0.5 g (proposal §1.3)
    DRAIN_STALL_S = 15             # the mass stopped falling for 15 s: the suction reached the bottom
    DRAIN_TOL_G = 0.2
    ROTATION_MAX_S = 120           # wait for the rotation to reach the dock (REQUIREMENTS G4)

    # ------------------------------------------------------------------ pH
    # The EZO-pH delivers pH (already with its own calibration), not mV. The contract wants the raw mV. Until it is
    # replaced by a front end that gives mV (isolated ADC) or the EZO is left uncalibrated, the firmware returns
    # mV = −S·(pH − 7) with the Nernst S at the cell temperature. ESTIMATED / PENDING (README).
    PH_E0_MV = 0.0


# D5 (2026-12-19): 4 PAIR BOARDS on the crown, each with 1 MCP23017 + 4 DRV8833 between the 2 cassettes it drives
# (monitor-diy/torre_dupla/placas.html, generated by _ferramentas/protoboard/torre_placas.py). Port A = connector J1 =
# counter-clockwise cassette; port B = J2 = clockwise. Inside the cassette, the mini at position j (0–3, CAS_K order in
# torre.scad) uses bits 2j (IN a) and 2j + 1 (IN b): j = 0, 1 on the port's 1st DRV8833, j = 2, 3 on the 2nd.
CAS_K = {"K1": (4, 3, 1, 2), "K2": (6, 5, 7, 8), "K3": (9, 11, 10, 12), "K4": (13, 14, 15, 16), "K5": (17, 18, 19, 20),
         "K6": (21, 22, 23, 24), "K7": (25, 27, 28, 26), "K8": (30, 31, 29, 32)}      # torre.scad (D4): channel at each position
BOARD_OF_CASSETTE = {"K3": (0, "A"), "K2": (0, "B"),       # U1 0x20, at −20°
                     "K1": (1, "A"), "K8": (1, "B"),       # U2 0x21, at 51°
                     "K5": (2, "A"), "K4": (2, "B"),       # U3 0x22, at 129°
                     "K7": (3, "A"), "K6": (3, "B")}       # U4 0x23, at 201°


def mcp_of_channel(k, n_chips=4):
    """channel k (1–32) → (chip, port, bit IN a, bit IN b), through the pair board of its cassette."""
    for cas, channels in CAS_K.items():
        if k in channels:
            chip, port = BOARD_OF_CASSETTE[cas]
            if chip >= n_chips:
                break
            j = channels.index(k)
            return (chip, port, 2 * j, 2 * j + 1)
    raise ValueError("channel outside the expander")
