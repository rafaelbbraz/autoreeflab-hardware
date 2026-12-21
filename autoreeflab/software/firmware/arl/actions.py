# actions.py — the contract actions on each instrument. Each method receives `args` (line CRC and format already
# checked) and returns `res` or (`res`, cell). Tel/evt go through self.n.emit(). Everything that switches something on
# goes through self.safety (interlocks) and every wait is self.n.wait() (keeps watching and serving the network).
from arl import clock
from arl.safety import CommandError, Interlock
from arl.core import r4


def _num(a, name, minimum, maximum, required=True, default=None, integer=False):
    v = a.get(name, default)
    if v is None:
        if required:
            raise CommandError("format", "missing %s" % name)
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or (integer and not isinstance(v, int)):
        raise CommandError("format", "%s is not a number" % name)
    if not minimum <= v <= maximum:
        raise CommandError("limit", "%s = %s outside %s–%s" % (name, v, minimum, maximum))
    return v


class Actions:
    def __init__(self, n):
        self.n, self.cfg, self.hal, self.safety = n, n.cfg, n.hal, n.safety

    def stop(self, a):
        self.safety.all_off()
        return {}

    def _read_channels(self, a):
        channels = a.get("channels")
        if not isinstance(channels, list) or not channels:
            raise CommandError("format", "read requires channels")
        for c in channels:
            if c not in self.cfg.READ_CHANNELS:
                raise CommandError("format", "read channel %s does not exist on %s" % (c, self.cfg.DEV))
        return channels

    def _as7341(self, data, cell):
        for k, v in self.hal.as7341(cell).items():
            data["as7341_" + k] = v


# ====================================================================================================== tower
class TowerActions(Actions):
    """dual tower: cells t (titration) and c (color); dose by mass on the cell scale."""

    def _cell(self, a):
        c = a.get("cell")
        if c not in self.cfg.CELLS:
            raise CommandError("format", "cell must be t or c")
        return c

    def _channel(self, a, cell, default=None):
        k = a.get("channel", default)
        if not isinstance(k, int) or isinstance(k, bool) or k not in self.cfg.CHANNELS:
            raise CommandError("format", "channel %s does not exist on the tower" % k)
        if self.cfg.CHANNELS[k][1] != cell:
            raise CommandError("format", "channel %d belongs to cell %s, not %s" % (k, self.cfg.CHANNELS[k][1], cell))
        return k

    def _mass(self, cell):
        if self.cfg.REQUIRES_DOCK and not self.hal.dock():
            raise Interlock("dock", "tower out of its dock: does not weigh")
        return self.hal.mass_g(cell)

    def _pump(self, cell, k, target, tol):
        """gravimetric dose (monitor-diy/firmware_pico/bombas.py): continuous up to OPEN_FRACTION of the target, then
        pulses reading the scale. Mass ceiling armed in safety (target + tol) and time ceiling per pump. Returns the real mass."""
        cfg = self.cfg
        m0 = self._mass(cell)
        if m0 + target > cfg.MAX_MASS_G:
            raise CommandError("limit", "cell %s would exceed %.1f g (holds %.2f g)" % (cell, cfg.MAX_MASS_G, m0))
        ctype = cfg.CHANNELS[k][2]
        ceiling_ms = (cfg.TIME_FACTOR * target / cfg.NOMINAL_FLOW_G_S[ctype] + cfg.TIME_MARGIN_S) * 1000
        self.safety.arm_mass(cell, m0 + target + tol)
        try:
            self.safety.pump_on(k, 1, ceiling_ms)
            t_open = clock.now()
            # continuous up to OPEN_FRACTION of the target, or closer when the tolerance is tight (pulses only close the
            # last 4 tolerances: a few dozen pulses at most)
            open_to = max(target * cfg.OPEN_FRACTION, target - 4 * tol)
            while self._mass(cell) - m0 < open_to:
                self.n.wait(cfg.PERIOD_MS)
            self.safety.pump_off(k)
            pulse_ms = self._pulse_ms(self._mass(cell) - m0, clock.since(t_open), tol)
            self.n.wait(cfg.SETTLE_MS)
            pulses = 0
            while self._mass(cell) - m0 < target - tol / 2:
                if pulses >= cfg.MAX_PULSES:
                    raise CommandError("limit", "incomplete dose on channel %d: %.4f of %.4f g in %d pulses"
                                       % (k, self._mass(cell) - m0, target, pulses))
                before = self._mass(cell)
                self.safety.pump_on(k, 1, ceiling_ms)
                self.n.wait(pulse_ms)
                self.safety.pump_off(k)
                self.n.wait(cfg.SETTLE_MS)
                pulses += 1
                pulse_ms = self._next_pulse_ms(pulse_ms, self._mass(cell) - before, tol)
        finally:
            self.safety.pump_off(k)
            self.safety.disarm_mass()
        real = self._mass(cell) - m0
        if real > target + tol:
            raise CommandError("limit", "dose of %.4f g on channel %d exceeded %.4f ± %.4f g" % (real, k, target, tol))
        return real

    def _pulse_ms(self, moved_g, open_ms, tol):
        """fine-dose pulse: what moves at most a quarter of the tolerance at the flow measured in the continuous phase
        (each mini has its own flow), between PULSE_MIN_MS and PULSE_MS"""
        cfg = self.cfg
        if moved_g <= 0 or open_ms <= 0:
            return cfg.PULSE_MS
        flow_g_ms = moved_g / open_ms
        return int(max(cfg.PULSE_MIN_MS, min(cfg.PULSE_MS, tol / 4 / flow_g_ms)))

    def _next_pulse_ms(self, pulse_ms, moved_g, tol):
        """feedback on each pulse: moved less than tol/8 → double it; more than tol/4 → halve it (any clock, any mini)"""
        cfg = self.cfg
        if moved_g < tol / 8:
            return min(cfg.PULSE_MS, pulse_ms * 2)
        if moved_g > tol / 4:
            return max(cfg.PULSE_MIN_MS, pulse_ms // 2)
        return pulse_ms

    def _drain(self, cell, leave_g):
        cfg = self.cfg
        k = cfg.WASTE[cell]
        m = self._mass(cell)
        if m <= leave_g + cfg.DRAIN_TOL_G:
            return m
        self.safety.pump_on(k, 1)
        try:
            last, t_last = m, clock.now()
            while m > leave_g + cfg.DRAIN_TOL_G:
                self.n.wait(cfg.PERIOD_MS)
                m = self._mass(cell)
                if m < last - 0.05:
                    last, t_last = m, clock.now()
                elif clock.since(t_last) > cfg.DRAIN_STALL_S * 1000:
                    break            # the mass stopped falling: the suction reached the bottom
        finally:
            self.safety.pump_off(k)
        return self._mass(cell)

    def _stir_for(self, cell, rpm, s):
        self.safety.stirrer(cell, min(1.0, rpm / self.cfg.RPM_MAX))
        try:
            self.n.wait(s * 1000)
        finally:
            self.safety.stirrer(cell, 0)

    def _as7341_lit(self, data, cell):
        """the cell's white LED on only while the AS7341 integrates (it heats and fades the reagents otherwise)"""
        self.hal.led(cell, True)
        try:
            self.n.wait(self.cfg.AS7341_LED_MS)
            self._as7341(data, cell)
        finally:
            self.hal.led(cell, False)

    # ------------------------------------------------------------------ actions
    def dose(self, a):
        cell = self._cell(a)
        k = self._channel(a, cell)
        if "mass_g" not in a:
            raise CommandError("format", "on the tower the dose is by mass (mass_g)")
        target = _num(a, "mass_g", 0.0001, 50)
        ceiling = getattr(self.cfg, "MAX_DOSE_G", {}).get(self.cfg.CHANNELS[k][2])
        if ceiling is not None and target > ceiling:
            raise CommandError("limit", "a dose on channel %d is at most %.2f g (asked %.4f g)" % (k, ceiling, target))
        tol = _num(a, "tolerance_g", self.cfg.DOSE_TOL_MIN_G, 5, required=False)   # the protocol's, when it sets one
        if tol is None:
            tol = max(self.cfg.DOSE_TOL_G, self.cfg.DOSE_TOL_REL * target)
        real = r4(self._pump(cell, k, target, tol))
        self.n.emit("evt", {"cell": cell, "t_ms": self.n.t_ms(), "event": "dose_done", "data": {"channel": k, "mass_g": real}})
        return {"mass_g": real, "channel": k}, cell

    def rinse(self, a):
        cell = self._cell(a)
        cycles = _num(a, "cycles", 1, 10, integer=True)
        acid = a.get("acid") is True
        cfg = self.cfg
        for i in range(cycles):
            self._drain(cell, 0)
            k = cfg.HCL[cell] if acid and i == 0 else cfg.RO[cell]
            self._pump(cell, k, cfg.RINSE_G, cfg.RINSE_G * 0.2)
            self._stir_for(cell, cfg.RINSE_RPM, cfg.RINSE_STIR_S)
            self._drain(cell, 0)
        return {"cycles": cycles, "mass_g": r4(self._mass(cell))}, cell

    def drain(self, a):
        cell = self._cell(a)
        leave = _num(a, "leave_mL", 0, 50, required=False, default=0)
        return {"mass_g": r4(self._drain(cell, leave * self.cfg.G_PER_ML))}, cell

    def stir(self, a):
        cell = self._cell(a)
        rpm = _num(a, "rpm", 0, 1500, integer=True)
        s = _num(a, "s", 0, 3600, required=False)
        if s:
            self._stir_for(cell, rpm, s)
        else:
            self.safety.stirrer(cell, min(1.0, rpm / self.cfg.RPM_MAX))   # stays on; the safe state switches it off
        return {"rpm": rpm}, cell

    def purge(self, a):
        cell = self._cell(a)
        times = _num(a, "times", 1, 5, integer=True)
        k = self._channel(a, cell, self.cfg.SAMPLE[cell])
        g = getattr(self.cfg, "PURGE_G_OF", {}).get(self.cfg.CHANNELS[k][2], self.cfg.PURGE_G)
        for _ in range(times):
            m0 = self._mass(cell)
            self._pump(cell, k, g, g * 0.2)
            self._drain(cell, m0)
        return {"times": times, "channel": k}, cell

    def rotate(self, a):
        g = _num(a, "drawer", 0, self.cfg.N_DRAWERS - 1, integer=True)
        if self.safety.pumps_on:
            raise Interlock("cell_busy", "pump on: does not rotate")
        self.safety._can_switch_on(False)
        self.hal.rotate_to(g)
        t0 = clock.now()
        while self.hal.rotation() != (g, True):
            if clock.since(t0) > self.cfg.ROTATION_MAX_S * 1000:
                raise CommandError("timeout", "rotation did not reach drawer %d" % g)
            self.n.wait(self.cfg.PERIOD_MS)
        self.n.emit("evt", {"t_ms": self.n.t_ms(), "event": "rotate_done", "data": {"drawer": g}})
        return {"drawer": g}

    def read(self, a):
        channels = self._read_channels(a)
        cell = a.get("cell")
        if cell is not None and cell not in self.cfg.CELLS:
            raise CommandError("format", "cell must be t or c")
        data = {}
        for c in channels:
            if c in self.cfg.CELL_SENSORS and cell is None:
                raise CommandError("format", "reading %s on the tower requires the cell" % c)
            if c == "ph":
                if cell != self.cfg.PH_ONLY_IN:
                    raise CommandError("format", "pH only exists in cell %s" % self.cfg.PH_ONLY_IN)
                data["ph_mV"] = round(self.hal.ph_mV(cell), 2)
            elif c == "temperature":
                data["temperature_C"] = round(self.hal.temperature_C(cell), 2)
            elif c == "mass":
                data["mass_g"] = r4(self._mass(cell))
            elif c == "as7341":
                self._as7341_lit(data, cell)
            elif c == "ec":
                data["ec_mS"] = round(self.hal.ec_mS(), 3)
        tel = {"t_ms": self.n.t_ms(), "data": data}
        if cell is not None:
            tel["cell"] = cell
        self.n.emit("tel", tel)
        return {}, cell


# ====================================================================================================== probes
class ProbesActions(Actions):
    """sump probes: read only (pH, ORP, temperature). No cell."""

    def read(self, a):
        if "cell" in a:
            raise CommandError("format", "cell only exists on the tower")
        data = {}
        for c in self._read_channels(a):
            if c == "ph":
                data["ph_mV"] = round(self.hal.ph_mV(None), 2)
            elif c == "orp":
                data["orp_mV"] = round(self.hal.orp_mV(), 1)
            elif c == "temperature":
                data["temperature_C"] = round(self.hal.temperature_C(None), 2)
        self.n.emit("tel", {"t_ms": self.n.t_ms(), "data": data})
        return {}


# ====================================================================================================== fluorometer
class FluorometerActions(Actions):
    """fluorometer: 5 minis on one cuvette; dose by volume (time × calibrated flow)."""

    def __init__(self, n):
        Actions.__init__(self, n)
        self.volume_uL = 0.0          # estimated as the sum of the doses (no scale)

    def _channel(self, a, default=None):
        k = a.get("channel", default)
        if not isinstance(k, int) or isinstance(k, bool) or k not in self.cfg.CHANNELS:
            raise CommandError("format", "channel %s does not exist on the fluorometer (1–%d)" % (k, len(self.cfg.CHANNELS)))
        return k

    def _pump_uL(self, k, uL):
        if self.cfg.CHANNELS[k][2] != "waste" and self.volume_uL + uL > self.cfg.MAX_VOLUME_UL:
            raise CommandError("limit", "the cuvette would exceed %d µL" % self.cfg.MAX_VOLUME_UL)
        ms = uL / self.cfg.UL_S[k] * 1000
        self.safety.pump_on(k, 1, self.cfg.TIME_FACTOR * ms + self.cfg.TIME_MARGIN_S * 1000)
        try:
            self.n.wait(ms)
        finally:
            self.safety.pump_off(k)
        self.volume_uL += uL

    def _drain(self):
        k = self.cfg.WASTE[None]
        self.safety.pump_on(k, 1)
        try:
            self.n.wait(min(self.cfg.DRAIN_S, self.cfg.MAX_TIME_S["waste"] - 1) * 1000)
        finally:
            self.safety.pump_off(k)
        self.volume_uL = 0.0

    def dose(self, a):
        k = self._channel(a)
        if "volume_uL" not in a:
            raise CommandError("format", "on the fluorometer the dose is by volume (volume_uL)")
        uL = _num(a, "volume_uL", 0.1, 50000)
        self._pump_uL(k, uL)
        self.n.emit("evt", {"t_ms": self.n.t_ms(), "event": "dose_done", "data": {"channel": k, "volume_uL": uL}})
        return {"volume_uL": uL, "channel": k}

    def rinse(self, a):
        cycles = _num(a, "cycles", 1, 10, integer=True)
        for _ in range(cycles):
            self._drain()
            self._pump_uL(self.cfg.RO[None], self.cfg.RINSE_UL)
            self._drain()
        return {"cycles": cycles}

    def drain(self, a):
        self._drain()
        return {}

    def purge(self, a):
        times = _num(a, "times", 1, 5, integer=True)
        k = self._channel(a, self.cfg.SAMPLE[None])
        for _ in range(times):
            self._pump_uL(k, 500)
            self._drain()
        return {"times": times, "channel": k}

    def read(self, a):
        """each method: dark (LED off) → LED lit → reading; signal = lit − dark. One LED at a time."""
        data = {}
        for c in self._read_channels(a):
            led, inp = self.cfg.METHODS[c]
            dark = self.hal.opt101_V(inp)
            self.hal.fluor_led(led, True)
            try:
                self.n.wait(self.cfg.LED_READ_MS)
                lit = self.hal.opt101_V(inp)
            finally:
                self.hal.fluor_led(led, False)
            data[c + "_V"] = round(lit, 6)
            data[c + "_dark_V"] = round(dark, 6)
            data[c + "_signal_V"] = round(lit - dark, 6)
        self.n.emit("tel", {"t_ms": self.n.t_ms(), "data": data})
        return {}


# ====================================================================================================== power box
class PowerBoxActions(Actions):
    """power box: nothing to command (stop and state only); its signals and battery are read by arl/duties.py"""


ACTIONS = {"tower": TowerActions, "probes": ProbesActions, "fluorometer": FluorometerActions,
           "power-box": PowerBoxActions}
