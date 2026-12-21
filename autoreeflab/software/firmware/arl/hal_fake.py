# hal_fake.py — FAKE HAL for the PC (CPython): the whole firmware runs against simple physics, in the tests and in the
# end-to-end run (pc.py). It does not go to the Pico.
#
# Physics (ESTIMATED, only so the tests have something to measure):
#  - each running pump moves mass in its cell at the flow of its type (g/s, fast on purpose so the test does not take
#    long); the waste removes; `factor[channel]` changes the flow of one mini (0 = jammed, 100 = runaway);
#  - cell t: seawater carbonate + borate + water chemistry in a closed system (arl/seawater.py, the port of
#    calc/src/seawater.rs: K1/K2 Lueker 2000, KB Dickson 1990, Kw Millero 1995). The sample brings alkalinity, DIC and
#    boron (TA 2.5 mmol/kg ≈ 7.2 dKH at pH 8.1, salinity 35), KH TIT (channel 6, HCl 0.05 mol/kg) removes alkalinity,
#    the pH comes from the charge balance; instant electrode mV = E0 − S·pH with E0 400 mV, the Nernst slope at the
#    cell temperature and a small Gaussian noise (seeded: the same seed gives the same curve);
#  - AS7341 (arl/fake_color.py, the mirror of calc/src/chem.rs): LED off = dark counts; cell c = the colored product of
#    each color method once all its reagents are in (Beer–Lambert per channel, extent 1 − exp(−t/τ), τ × tau_scale);
#    cell t = the Ca/Mg indicator turning from red to blue as EDTA (channels 8 and 11) takes the metal. `water` holds the
#    sump composition (ppm) the sample brings; `standard` = what the ARL-P1 bottle (channel 30) brings (mg/kg, in RO);
#  - fluorometer (arl/fake_fluor.py, the mirror of calc/src/fluor.rs): each OPT101 sees the cuvette's glow with its
#    LED lit (background + sample matrix + reagent + analyte; OPA reaction 1 − exp(−t/τ) since the OPA, τ × tau_scale),
#    dark ~5 mV with the LED off, relative noise `fluor_noise`; `water` also holds nh4 (ppm) and chlorophyll (µg/L);
#  - temperature 25 °C, EC 53 mS/cm, ORP 352 mV; leak, dock and rotation controlled by the test;
#  - power box: `alarms` = the signals in alarm (or a JSON list in `signal_file`, re-read at most every 100 ms: pc.py
#    --signals), `drs` = the battery reading (None = the DRS does not answer);
#  - the watchdog is the shim's machine.WDT: it keeps the last feed and tells whether the Pico would have reset.
import json
import math
import random
import machine
import utime
from arl import seawater as W
from arl import fake_color as FC
from arl import fake_fluor as FF
from arl.hal import HAL, NotAvailable, SensorError

# longest time one integration covers: 2 × the firmware's PERIOD_MS. A normal loop turn (sleep(0.02) returns after
# ~26-30 ms on macOS) is integrated in full; only a stalled host (CPU load, a frozen process) is cut, so the simulated
# pumps never jump past what the firmware checks between scale readings (at 4 g/s, 0.04 s moves at most 0.16 g)
MAX_STEP_S = 0.04
HCL_KH_TIT, HCL_CLEANING = 0.05, 0.1                       # mol/kg
FAST_FLOW = {"sample": 4.0, "ro": 4.0, "waste": 4.0, "hcl": 2.0, "tris": 2.0, "reagent": 0.05, "standard": 0.2}


class HalFake(HAL):
    has_rotation = True
    ROTATION_MS = 400

    def __init__(self, cfg, flow=None, seed=7):
        HAL.__init__(self, cfg)
        self.flow = dict(FAST_FLOW, **(flow or {}))
        self.factor = {}                      # channel → flow multiplier
        cells = cfg.CELLS or (None,)
        self.cells = {c: {"kg": 0.0, "alk": 0.0, "dic": 0.0, "bt": 0.0, "tris": 0.0} for c in cells}
        self.mix = {c: {"an": {}, "reag": {}, "edta": 0.0, "sample_kg": 0.0, "done": {}} for c in cells}
        self.water = dict(FC.WATER, **FF.WATER)   # ppm (µg/L for chlorophyll) the sample brings (the "sump")
        self.standard = dict(FC.STANDARD)     # mg/kg the standard bottle brings (a test may degrade it)
        self.pumped = {}                      # channel → g moved so far (for the tests)
        self.tau_scale = 1.0                  # pc.py --fast: color reactions 100 × faster
        self.color_noise = 0.001              # relative noise of the AS7341 counts (ESTIMATED)
        self.fluor_noise = 0.002              # relative noise of the fluorometer glow (LED + OPT101, ESTIMATED)
        self.pumps = {}                       # channel → direction
        self.stirrers = {}
        self.leds = {}
        self.status_led_on = None
        self.leaking = False
        self.out_of_dock = False
        self.rotation_target, self.rotation_t0, self.drawer = None, None, 0
        self.temperature = 25.0
        self.ph_sump = 8.15
        self.salinity = 35.0
        self.sample_ta, self.sample_ph = 2.5e-3, 8.1            # mol/kg, total scale
        self.e0_mV, self.noise_mV = 400.0, 0.1
        self.max_per_cell = {}                # cell → largest number of pumps on together (for the tests)
        self.history = []                     # (ticks, channel, direction)
        self.wdt = None
        self.cause = "power_on"
        self.rnd = random.Random(seed)
        self.sensor_failure = None            # name of the sensor that will raise OSError
        self.alarms = set()                   # power box: signals in alarm
        self.signal_file = None               # power box (pc.py --signals): JSON list of the signals in alarm
        self._signals_t = None
        self.drs = {"vbat_V": 26.41, "ibat_A": 0.52, "tbat_C": 24.1, "vout_V": 24.02, "iout_A": 2.9, "faults": []}
        self._t = utime.ticks_ms()
        self.all_off()

    # ------------------------------------------------------------------ physics
    def _integrate(self):
        now = utime.ticks_ms()
        # a stalled host (CPU load) must not jump the simulated pumps past the dose ceiling: the firmware checks the mass
        # between integrations, so each step is capped at MAX_STEP_S (a normal loop turn passes whole)
        # (the fluorometer doses by time, with no scale to check: its minis integrate the whole interval)
        dt = utime.ticks_diff(now, self._t) / 1000
        if not hasattr(self.cfg, "UL_S"):
            dt = min(dt, MAX_STEP_S)
        self._t = now
        if dt <= 0:
            return
        for channel, direction in self.pumps.items():
            if direction != 1:
                continue
            name, cell, ctype = self.cfg.CHANNELS[channel]
            if hasattr(self.cfg, "UL_S"):
                g = self.cfg.UL_S[channel] / 1000 * dt * self.factor.get(channel, 1.0)
            else:
                g = self.flow[ctype] * dt * self.factor.get(channel, 1.0)
            c = self.cells[cell]
            self.pumped[channel] = self.pumped.get(channel, 0.0) + g
            if ctype == "waste":
                f = 0.0 if c["kg"] <= g / 1000 else (c["kg"] - g / 1000) / c["kg"]
                for k in c:
                    c[k] *= f
                self._scale_mix(cell, f)
                continue
            kg = g / 1000
            if ctype == "sample":
                self.add_sample(cell, kg)
            elif ctype == "standard":
                self.add_standard(cell, kg)
            elif ctype == "hcl":
                self.add_acid(cell, kg, HCL_CLEANING)
            elif channel == 6 and self.cfg.DEV == "tower":
                self.add_acid(cell, kg, HCL_KH_TIT)
            else:
                c["kg"] += kg
                if ctype == "tris":
                    c["tris"] += 0.04 * kg
                if ctype == "reagent":
                    self.add_reagent(cell, channel, kg)

    def add_sample(self, cell, kg):
        """kg of seawater (TA sample_ta, pH sample_ph) into the cell"""
        c = self.cells[cell]
        c["kg"] += kg
        m = self.mix[cell]
        m["sample_kg"] += kg
        for k, ppm in self.water.items():
            m["an"][k] = m["an"].get(k, 0.0) + ppm * kg
        c["alk"] += self.sample_ta * kg
        c["dic"] += W.dic_from(self.sample_ta, self.sample_ph, self.salinity, self.temperature) * kg
        c["bt"] += W.bt(self.salinity) * kg

    def add_standard(self, cell, kg):
        """kg of ARL-P1 into the cell: the analytes of the color methods in RO (no alkalinity, no boron)"""
        self.cells[cell]["kg"] += kg
        an = self.mix[cell]["an"]
        for k, mg_kg in self.standard.items():
            an[k] = an.get(k, 0.0) + mg_kg * kg

    def _scale_mix(self, cell, f):
        m = self.mix[cell]
        for d in (m["an"], m["reag"]):
            for k in d:
                d[k] *= f
        m["edta"] *= f
        m["sample_kg"] *= f
        if f == 0:
            m["done"] = {}

    def add_reagent(self, cell, channel, kg):
        """a kit reagent: EDTA titrant, indicator, or one of a color method (its reaction clock restarts)"""
        m = self.mix[cell]
        m["reag"][channel] = m["reag"].get(channel, 0.0) + kg
        m["edta"] += FC.EDTA.get(channel, 0.0) * kg
        if self.cfg.DEV == "fluorometer":
            if channel == FF.OPA_CHANNEL:
                m["done"]["opa"] = utime.ticks_ms()
            elif channel == FF.STANDARD_CHANNEL:
                m["an"]["nh4"] = m["an"].get("nh4", 0.0) + FF.STANDARD_NH4_PPM * kg
            return
        for name, meth in FC.COLOR.items():
            if channel in meth["needs"] and all(m["reag"].get(k, 0) > FC.REAGENT_MIN_KG for k in meth["needs"]):
                m["done"][name] = utime.ticks_ms()

    def _extent(self, cell, name, meth):
        t0 = self.mix[cell]["done"].get(name)
        if t0 is None:
            return 0.0
        return 1.0 - math.exp(-utime.ticks_diff(utime.ticks_ms(), t0) / 1000.0 / (meth["tau_s"] * self.tau_scale))

    def add_acid(self, cell, kg, conc):
        """kg of HCl at conc mol/kg into the cell: removes alkalinity"""
        c = self.cells[cell]
        c["kg"] += kg
        c["alk"] -= conc * kg

    def _sensor(self, name):
        self._integrate()
        if self.sensor_failure == name:
            raise SensorError("%s does not answer (fake)" % name)

    # ------------------------------------------------------------------ actuators
    def pump(self, channel, direction):
        self._integrate()
        if channel not in self.cfg.CHANNELS:
            raise NotAvailable("pump %s" % channel)
        if direction:
            self.pumps[channel] = direction
        elif channel in self.pumps:
            del self.pumps[channel]
        self.history.append((utime.ticks_ms(), channel, direction))
        per = {}
        for k in self.pumps:
            c = self.cfg.CHANNELS[k][1]
            per[c] = per.get(c, 0) + 1
        for c, n in per.items():
            self.max_per_cell[c] = max(self.max_per_cell.get(c, 0), n)

    def stirrer(self, cell, fraction):
        if cell not in self.cfg.PIN_STIRRER:
            raise NotAvailable("stirrer of cell %s" % cell)
        self.stirrers[cell] = fraction

    def led(self, cell, on):
        self.leds[cell] = on

    def rotate_to(self, drawer):
        self.rotation_target, self.rotation_t0 = drawer, utime.ticks_ms()

    def rotation(self):
        if self.rotation_target is not None:
            if utime.ticks_diff(utime.ticks_ms(), self.rotation_t0) < self.ROTATION_MS:
                return (None, False)
            self.drawer, self.rotation_target = self.rotation_target, None
        return (self.drawer, not self.out_of_dock)

    def all_off(self):
        self._integrate()
        for k in list(self.pumps):
            self.history.append((utime.ticks_ms(), k, 0))
        self.pumps = {}
        self.stirrers = {}
        self.leds = {}

    def any_on(self):
        return bool(self.pumps) or any(v > 0 for v in self.stirrers.values())

    # ------------------------------------------------------------------ sensors
    def mass_g(self, cell):
        self._sensor("scale")
        return self.cells[cell]["kg"] * 1000 + self.rnd.gauss(0, 0.0003)

    def ph_real(self, cell="t"):
        c = self.cells[cell]
        if c["kg"] <= 1e-6:
            return 7.0
        if c["tris"] > 0 and c["alk"] == 0:
            return W.ph_tris(self.salinity, self.temperature)
        return W.ph_of(c["alk"] / c["kg"], c["dic"] / c["kg"], c["bt"] / c["kg"], self.salinity, self.temperature)

    def ph_mV(self, cell):
        self._sensor("ph")
        ph = self.ph_sump if cell is None else self.ph_real(cell)
        return self.e0_mV - W.nernst(self.temperature) * ph + self.rnd.gauss(0, self.noise_mV)

    def temperature_C(self, cell):
        self._sensor("temperature")
        return self.temperature

    def ec_mS(self):
        self._sensor("ec")
        return 53.0

    def orp_mV(self):
        self._sensor("orp")
        return 352.0

    def as7341(self, cell):
        """counts of the cell's AS7341: dark with the LED off; the empty vial gives exactly BASE"""
        self._sensor("as7341")
        if not self.leds.get(cell):
            return {k: FC.DARK for k in FC.BASE}
        c, m = self.cells[cell], self.mix[cell]
        if c["kg"] <= 1e-6:
            return dict(FC.BASE)
        view = {"kg": c["kg"], "an": m["an"], "reag": m["reag"], "edta": m["edta"]}
        if cell == "t":
            bands = FC.titration_bands(view, W.density(self.salinity))
        else:
            bands = FC.color_bands(view, lambda name, meth: self._extent(cell, name, meth))
        flat = FC.SAMPLE_BACKGROUND * m["sample_kg"] / c["kg"]
        return {k: max(0, int(round(v * (1 + self.rnd.gauss(0, self.color_noise))))) for k, v in FC.counts(bands, flat).items()}

    def fluor_led(self, led, on):
        self.leds[led] = on

    def opt101_V(self, input_n):
        """dark ~5 mV; with the method LED lit, adds the cuvette's glow (fake_fluor: the ruby goes into "chl")"""
        self._sensor("ads1220")
        channel = {0: "opa", 1: "chl"}[input_n]
        if not self.leds.get({0: "uv", 1: "blue"}[input_n]):
            return FF.DARK_V
        c, m = self.cells[None], self.mix[None]
        meth = FF.METHODS[channel]
        extent = 1.0
        if channel == "opa":
            t0 = m["done"].get("opa")
            extent = 0.0 if t0 is None else 1.0 - math.exp(-utime.ticks_diff(utime.ticks_ms(), t0) / 1000.0 / (meth["tau_s"] * self.tau_scale))
        reagent = m["reag"].get(FF.OPA_CHANNEL, 0.0) if channel == "opa" else 0.0
        g = FF.glow(channel, c["kg"], m["sample_kg"], reagent, m["an"].get(meth["analyte"], 0.0), extent)
        return FF.DARK_V + g * (1 + self.rnd.gauss(0, self.fluor_noise))

    def signal(self, pin):
        self._load_signals()
        for name, (p, level) in self.cfg.SIGNALS.items():
            if p == pin:
                return level if name in self.alarms else 1 - level
        raise NotAvailable("signal %s" % pin)

    def _load_signals(self):
        if self.signal_file is None:
            return
        now = utime.ticks_ms()
        if self._signals_t is not None and utime.ticks_diff(now, self._signals_t) < 100:
            return
        self._signals_t = now
        try:
            with open(self.signal_file) as f:
                self.alarms = set(json.load(f))
        except (OSError, ValueError):
            self.alarms = set()

    def battery(self):
        self._sensor("drs")
        return dict(self.drs) if self.drs else None

    def status_led(self, on):
        self.status_led_on = bool(on)

    def leak(self):
        return self.leaking

    def dock(self):
        return self.rotation()[1]

    # ------------------------------------------------------------------ system
    def watchdog_start(self, ms):
        self.wdt = machine.WDT(timeout=ms)

    def watchdog_feed(self):
        if self.wdt:
            self.wdt.feed()

    def reset_cause(self):
        return self.cause

    def random32(self):
        return random.getrandbits(32)

    def serial(self):
        return "FAKE-%s" % self.cfg.DEV.upper()
