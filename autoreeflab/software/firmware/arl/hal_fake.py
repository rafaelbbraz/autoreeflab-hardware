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
#  - temperature 25 °C, EC 53 mS/cm, ORP 352 mV; leak, dock and rotation controlled by the test;
#  - the watchdog is the shim's machine.WDT: it keeps the last feed and tells whether the Pico would have reset.
import random
import machine
import utime
from arl import seawater as W
from arl.hal import HAL, NotAvailable, SensorError

MAX_STEP_S = 0.02
HCL_KH_TIT, HCL_CLEANING = 0.05, 0.1                       # mol/kg
FAST_FLOW = {"sample": 4.0, "ro": 4.0, "waste": 4.0, "hcl": 2.0, "tris": 2.0, "reagent": 0.05}


class HalFake(HAL):
    has_rotation = True
    ROTATION_MS = 400

    def __init__(self, cfg, flow=None, seed=7):
        HAL.__init__(self, cfg)
        self.flow = dict(FAST_FLOW, **(flow or {}))
        self.factor = {}                      # channel → flow multiplier
        cells = cfg.CELLS or (None,)
        self.cells = {c: {"kg": 0.0, "alk": 0.0, "dic": 0.0, "bt": 0.0, "tris": 0.0} for c in cells}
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
        self._t = utime.ticks_ms()
        self.all_off()

    # ------------------------------------------------------------------ physics
    def _integrate(self):
        now = utime.ticks_ms()
        # a stalled host (CPU load) must not jump the simulated pumps past the dose ceiling: the firmware checks the mass
        # between integrations, so each step is capped (at the fast flows, 0.02 s moves at most 0.08 g)
        dt = min(utime.ticks_diff(now, self._t) / 1000, MAX_STEP_S)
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
            if ctype == "waste":
                f = 0.0 if c["kg"] <= g / 1000 else (c["kg"] - g / 1000) / c["kg"]
                for k in c:
                    c[k] *= f
                continue
            kg = g / 1000
            if ctype == "sample":
                self.add_sample(cell, kg)
            elif ctype == "hcl":
                self.add_acid(cell, kg, HCL_CLEANING)
            elif channel == 6 and self.cfg.DEV == "tower":
                self.add_acid(cell, kg, HCL_KH_TIT)
            else:
                c["kg"] += kg
                if ctype == "tris":
                    c["tris"] += 0.04 * kg

    def add_sample(self, cell, kg):
        """kg of seawater (TA sample_ta, pH sample_ph) into the cell"""
        c = self.cells[cell]
        c["kg"] += kg
        c["alk"] += self.sample_ta * kg
        c["dic"] += W.dic_from(self.sample_ta, self.sample_ph, self.salinity, self.temperature) * kg
        c["bt"] += W.bt(self.salinity) * kg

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
        self._sensor("as7341")
        base = {"f1": 812, "f2": 2301, "f3": 4410, "f4": 6120, "f5": 8034, "f6": 9850, "f7": 12011, "f8": 18342,
                "clear": 30210, "nir": 1530}
        return dict(base)

    def fluor_led(self, led, on):
        self.leds[led] = on

    def opt101_V(self, input_n):
        """dark ~5 mV; with the method LED lit, adds the signal (the ruby goes into "chl")"""
        self._sensor("ads1220")
        led = {0: "uv", 1: "blue"}[input_n]
        return 0.005 + (({0: 0.42, 1: 0.31}[input_n]) if self.leds.get(led) else 0.0)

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
