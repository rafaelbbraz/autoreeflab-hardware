# hal.py — abstract hardware layer. The core and the actions only talk to this; the implementation touches the pins:
#   hal_pico.HalPico   the real Pico W (MicroPython)
#   hal_fake.HalFake   the PC (CPython), with simple physics for the tests and the end-to-end run (pc.py)
# Nothing here decides safety: the interlocks live in safety.py, on top of the HAL.


class NotAvailable(Exception):
    """sensor or actuator this instrument does not have"""


class SensorError(OSError):
    """reading that failed (I2C without answer, sensor without calibration…)"""


class HAL:
    has_rotation = False

    def __init__(self, cfg):
        self.cfg = cfg

    def start(self):
        """leaves everything off (the outputs already boot at 0 through the pull-downs, doc 04 §4)"""
        self.all_off()

    # ------------------------------------------------------------------ actuators
    def pump(self, channel, direction):
        """direction: 1 forward, -1 reverse, 0 coast"""
        raise NotAvailable("pump")

    def stirrer(self, cell, fraction):
        raise NotAvailable("stirrer")

    def led(self, cell, on):
        raise NotAvailable("led")

    def status_led(self, on):
        """instrument status LED (D5); whoever has none ignores it"""
        pass

    def rotate_to(self, drawer):
        raise NotAvailable("rotation")

    def rotation(self):
        """(drawer at the front or None, stopped in the dock)"""
        return (None, self.dock())

    def all_off(self):
        pass

    # ------------------------------------------------------------------ sensors
    def mass_g(self, cell):
        raise NotAvailable("scale")

    def ph_mV(self, cell):
        raise NotAvailable("pH")

    def temperature_C(self, cell):
        raise NotAvailable("temperature")

    def ec_mS(self):
        raise NotAvailable("EC")

    def orp_mV(self):
        raise NotAvailable("ORP")

    def as7341(self, cell):
        """{f1…f8, clear, nir}: raw counts"""
        raise NotAvailable("AS7341")

    def fluor_led(self, led, on):
        """fluorometer: switches an excitation LED ("uv" or "blue") on/off"""
        raise NotAvailable("fluorometer LED")

    def opt101_V(self, input_n):
        """fluorometer: OPT101 voltage on the ADS1220 input, in volts"""
        raise NotAvailable("ADS1220")

    def signal(self, pin):
        """power box: raw level (0/1) of a signal input (power_box_config.SIGNALS)"""
        raise NotAvailable("signal %s" % pin)

    def battery(self):
        """power box: the DRS-480 reading (drs_modbus.DRS.read: vbat_V, ibat_A, tbat_C, vout_V, iout_A, faults) or None"""
        return None

    def leak(self):
        """True = leak loop open"""
        return False

    def dock(self):
        """True = tower in its dock (or instrument without rotation)"""
        return True

    # ------------------------------------------------------------------ system
    def watchdog_start(self, ms):
        pass

    def watchdog_feed(self):
        pass

    def reset_cause(self):
        return "unknown"

    def random32(self):
        return 0

    def serial(self):
        return "no-serial"
