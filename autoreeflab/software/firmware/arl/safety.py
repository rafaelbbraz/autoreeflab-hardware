# safety.py — interlocks in firmware. They hold whatever sends the commands: every pump and every stirrer goes through here.
#
#  1. leak: loop open → switches everything off and refuses to switch anything on while it stays open;
#  2. maximum time per pump: each pump has a ceiling per type (config MAX_TIME_S) and, per dose, the time predicted by
#     the nominal flow × TIME_FACTOR + margin; exceeded → switches everything off;
#  3. dose limited by the scale: during a dose, the cell mass has a ceiling (target + tolerance); exceeded → off;
#  4. one pump per cell (tower.map.json "pumps_per_cell": 1): refuses to switch on a 2nd pump on the same cell;
#  5. tower out of its dock (reed): does not dose nor weigh.
# The loop safety relay cuts the actuators by wire anyway (doc 04 §1); this is the firmware layer.
from arl import clock


class Interlock(Exception):
    def __init__(self, reason, msg):
        Exception.__init__(self, msg)
        self.reason, self.msg = reason, msg


class CommandError(Exception):
    """command that cannot be done (contract code: format, limit, sensor, timeout, unknown_action…)"""

    def __init__(self, code, msg):
        Exception.__init__(self, msg)
        self.code, self.msg = code, msg


class Safety:
    def __init__(self, cfg, hal):
        self.cfg, self.hal = cfg, hal
        self.pumps_on = {}          # channel → (ticks when switched on, ceiling in ms)
        self.stirring = {}          # cell → fraction
        self.mass_limit = None      # (cell, g): mass ceiling during a dose

    def cell_of_channel(self, channel):
        return self.cfg.CHANNELS[channel][1]

    # ------------------------------------------------------------------ switch off
    def all_off(self):
        self.pumps_on = {}
        self.stirring = {}
        self.mass_limit = None
        self.hal.all_off()

    # ------------------------------------------------------------------ switch on
    def _can_switch_on(self, requires_dock):
        if self.hal.leak():
            self.all_off()
            raise Interlock("leak", "leak loop open: nothing switches on")
        if requires_dock and self.cfg.REQUIRES_DOCK and not self.hal.dock():
            raise Interlock("dock", "tower out of its dock")

    def pump_on(self, channel, direction=1, ceiling_ms=None):
        if channel not in self.cfg.CHANNELS:
            raise CommandError("format", "channel %s does not exist on this instrument" % channel)
        self._can_switch_on(True)
        cell = self.cell_of_channel(channel)
        if self.cfg.PUMPS_PER_CELL == 1:
            for k in self.pumps_on:
                if k != channel and self.cell_of_channel(k) == cell:
                    raise Interlock("cell_busy", "pump %d already on in cell %s" % (k, cell))
        ceiling = self.cfg.MAX_TIME_S[self.cfg.CHANNELS[channel][2]] * 1000
        if ceiling_ms is not None and ceiling_ms < ceiling:
            ceiling = int(ceiling_ms)
        self.hal.pump(channel, direction)
        self.pumps_on[channel] = (clock.now(), ceiling)

    def pump_off(self, channel):
        self.hal.pump(channel, 0)
        if channel in self.pumps_on:
            del self.pumps_on[channel]

    def stirrer(self, cell, fraction):
        if fraction > 0:
            self._can_switch_on(False)
        self.hal.stirrer(cell, fraction)
        if fraction > 0:
            self.stirring[cell] = fraction
        elif cell in self.stirring:
            del self.stirring[cell]

    def arm_mass(self, cell, ceiling_g):
        self.mass_limit = (cell, ceiling_g)

    def disarm_mass(self):
        self.mass_limit = None

    # ------------------------------------------------------------------ watch (every step of the loop)
    def check(self):
        if not self.pumps_on and not self.stirring:
            return
        if self.hal.leak():
            self.all_off()
            raise Interlock("leak", "leak loop opened")
        for channel in self.pumps_on:
            t0, ceiling = self.pumps_on[channel]
            if clock.since(t0) > ceiling:
                self.all_off()
                raise Interlock("pump_time", "pump %d exceeded its maximum time (%d ms)" % (channel, ceiling))
        if self.pumps_on and self.cfg.REQUIRES_DOCK and not self.hal.dock():
            self.all_off()
            raise Interlock("dock", "tower left its dock with a pump on")
        if self.mass_limit is not None:
            cell, ceiling = self.mass_limit
            if any(self.cell_of_channel(k) == cell for k in self.pumps_on):
                m = self.hal.mass_g(cell)
                if m > ceiling:
                    self.all_off()
                    raise Interlock("mass", "mass %.4f g exceeded the dose ceiling %.4f g" % (m, ceiling))
