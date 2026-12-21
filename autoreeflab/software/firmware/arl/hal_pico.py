# hal_pico.py — real HAL of the Raspberry Pi Pico W (RP2040, MicroPython). NOT tested on a board (there is no board in
# this round): the PC tests only import it and exercise it with a fake I2C (tests/test_config.py).
#
# Pins and addresses come from the instrument configuration file (tower_config.py, probes_config.py,
# fluorometer_config.py), with the sources there. Here only the wiring:
#  - minis: MCP23017 → DRV8833 (2 bits per mini, tower_config.mcp_of_channel), or DRV8833 straight on GPIO (PINS_MINI);
#  - fluorometer: ADS1220 over SPI (2 OPT101) and one pin per LED current source (PIN_LED);
#  - scale and AS7341 of each cell behind the TCA9548A (the cell's channel); EZO-pH/EC/ORP on the main bus;
#  - DS18B20 over 1-Wire (MicroPython `onewire` and `ds18x20` modules, rp2 port);
#  - stirrers by PWM on a MOSFET; leak and dock are inputs with pull-up;
#  - watchdog: machine.WDT (rp2: at most 8388 ms, MicroPython documentation, machine.WDT).
import os
import json
import machine
import utime
from arl.hal import HAL, NotAvailable, SensorError
from arl.drivers.mcp23017 import MCP23017
from arl.drivers import drv8833
from arl.drivers.tca9548a import TCA9548A
from arl.drivers.nau7802 import NAU7802
from arl.drivers.as7341 import AS7341
from arl.drivers.ezo import EZO
from arl.drivers.ads1220 import ADS1220
from arl.tower_config import mcp_of_channel

CAL_FILE = "cal.json"         # scale calibration: {"t": {"zero": counts, "g_per_count": x}, "c": {...}}
CAUSES = {getattr(machine, "PWRON_RESET", 1): "power_on", getattr(machine, "WDT_RESET", 3): "watchdog",
          getattr(machine, "SOFT_RESET", 5): "soft", getattr(machine, "HARD_RESET", 6): "hard"}


class HalPico(HAL):
    has_rotation = False         # the tower is turned by hand (config PIN_ROTATION = None)

    def __init__(self, cfg, i2c=None):
        HAL.__init__(self, cfg)
        if i2c is None and cfg.I2C_ID is not None:       # the power box has no I²C (its GP4/GP5 are signal inputs)
            i2c = machine.I2C(cfg.I2C_ID, sda=machine.Pin(cfg.PIN_SDA), scl=machine.Pin(cfg.PIN_SCL), freq=cfg.I2C_FREQ)
        self.i2c = i2c
        self.mcp = [MCP23017(self.i2c, a) for a in getattr(cfg, "MCP23017", ())]
        self.tca = TCA9548A(self.i2c, cfg.TCA9548A) if getattr(cfg, "TCA9548A", None) else None
        self.pwm = {}
        for cell, pin in cfg.PIN_STIRRER.items():
            p = machine.PWM(machine.Pin(pin, machine.Pin.OUT, value=0))
            p.freq(cfg.STIR_PWM_HZ)
            p.duty_u16(0)
            self.pwm[cell] = p
        self.led_uv = machine.Pin(cfg.PIN_LED_UV, machine.Pin.OUT, value=0) if getattr(cfg, "PIN_LED_UV", None) else None
        self.pins_mini = {k: (machine.Pin(a, machine.Pin.OUT, value=0), machine.Pin(b, machine.Pin.OUT, value=0))
                          for k, (a, b) in getattr(cfg, "PINS_MINI", {}).items()}
        self.pins_led = {n: machine.Pin(p, machine.Pin.OUT, value=0) for n, p in getattr(cfg, "PIN_LED", {}).items()}
        ps = getattr(cfg, "PIN_STATUS_LED", None)
        self.pin_status_led = machine.Pin(ps, machine.Pin.OUT, value=0) if ps is not None else None
        self._adc = None
        self.pin_leak = machine.Pin(cfg.PIN_LEAK, machine.Pin.IN, machine.Pin.PULL_UP) if cfg.PIN_LEAK is not None else None
        self.pin_dock = machine.Pin(cfg.PIN_DOCK, machine.Pin.IN, machine.Pin.PULL_UP) if cfg.PIN_DOCK is not None else None
        # power box: signal inputs (external 2.2 kΩ pull-up, T171) and the DRS over RS-485 (opened on first use)
        self.pins_signal = {p: machine.Pin(p, machine.Pin.IN) for p, _ in getattr(cfg, "SIGNALS", {}).values()}
        self._drs = None
        self.wdt = None
        self._scale, self._as = {}, {}
        self._ezo = {}
        self._ow = None
        self.cal = self._read_cal()

    # ------------------------------------------------------------------ support
    def _sel(self, cell):
        if self.tca is None:
            return lambda: None
        n = self.cfg.TCA_CHANNEL[cell]
        return lambda: self.tca.channel(n)

    def _read_cal(self):
        try:
            with open(CAL_FILE) as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def calibrate_scale(self, cell, grams=None):
        """from the REPL: calibrate_scale('t') with the cell empty (zero); then calibrate_scale('t', 20.0) with a known
        weight on it. Writes cal.json. (There is no calibration action in the contract: README pending item.)"""
        n = self._nau(cell)
        c = self.cal.get(cell, {})
        if grams is None:
            c["zero"] = n.mean(16)
        else:
            c["g_per_count"] = grams / (n.mean(16) - c["zero"])
        self.cal[cell] = c
        with open(CAL_FILE, "w") as f:
            json.dump(self.cal, f)
        return c

    def _nau(self, cell):
        if cell not in self._scale:
            self._scale[cell] = NAU7802(self.i2c, self._sel(cell))
        return self._scale[cell]

    def _as7341(self, cell):
        if cell not in self._as:
            self._as[cell] = AS7341(self.i2c, self._sel(cell))
        return self._as[cell]

    def _ez(self, addr):
        if addr not in self._ezo:
            self._ezo[addr] = EZO(self.i2c, addr)
        return self._ezo[addr]

    # ------------------------------------------------------------------ actuators
    def pump(self, channel, direction):
        if channel not in self.cfg.CHANNELS:
            raise NotAvailable("pump %s" % channel)
        if channel in self.pins_mini:          # DRV8833 straight on the Pico
            n1, n2 = drv8833._LEVELS[direction]
            a, b = self.pins_mini[channel]
            a.value(n1)
            b.value(n2)
            return
        chip, port, b1, b2 = mcp_of_channel(channel, len(self.mcp))
        drv8833.mini(self.mcp[chip], port, b1, b2, direction)

    def stirrer(self, cell, fraction):
        if cell not in self.pwm:
            raise NotAvailable("stirrer of cell %s" % cell)
        self.pwm[cell].duty_u16(int(max(0.0, min(1.0, fraction)) * 65535))

    def led(self, cell, on):
        if self.led_uv is not None:
            self.led_uv.value(1 if on else 0)
        else:
            self._as7341(cell).led(on)

    def all_off(self):
        error = None
        for m in self.mcp:                     # every mini coasting (IN 0/0)
            try:
                m.clear()
            except OSError as e:
                error = e
        for a, b in self.pins_mini.values():
            a.value(0)
            b.value(0)
        for p in self.pins_led.values():
            p.value(0)
        for p in self.pwm.values():
            p.duty_u16(0)
        if self.led_uv is not None:
            self.led_uv.value(0)
        if error is not None:
            raise SensorError("I2C while switching the minis off: %s" % error)

    # ------------------------------------------------------------------ sensors
    def mass_g(self, cell):
        c = self.cal.get(cell)
        if not c or "g_per_count" not in c:
            raise SensorError("scale of cell %s without calibration (cal.json)" % cell)
        return (self._nau(cell).mean(4) - c["zero"]) * c["g_per_count"]

    def ph_mV(self, cell):
        # PENDING (README): the EZO-pH gives pH, not mV. mV through the Nernst slope at the temperature (ESTIMATED).
        ph = self._ez(self.cfg.EZO_PH).read()
        t = 25.0
        return self.cfg.PH_E0_MV - 59.16 * (t + 273.15) / 298.15 * (ph - 7.0)

    def orp_mV(self):
        return self._ez(self.cfg.EZO_ORP).read()

    def ec_mS(self):
        return self._ez(self.cfg.EZO_EC).read() / 1000.0          # the EZO-EC gives µS/cm

    def temperature_C(self, cell):
        if getattr(self.cfg, "EZO_RTD", None):          # sump probes: PT-1000 on the EZO-RTD (C4)
            return self._ez(self.cfg.EZO_RTD).read()
        import onewire
        import ds18x20
        if self._ow is None:
            self._ow = ds18x20.DS18X20(onewire.OneWire(machine.Pin(self.cfg.PIN_ONEWIRE)))
            self._roms = self._ow.scan()
        if not self._roms:
            raise SensorError("no DS18B20 on the 1-Wire")
        rom = self.cfg.DS18B20_ROM.get(cell)
        if rom is None:
            order = list(self.cfg.DS18B20_ROM)
            i = order.index(cell) if cell in order else 0
            rom = self._roms[min(i, len(self._roms) - 1)]
        elif isinstance(rom, str):
            rom = bytes(int(rom[i:i + 2], 16) for i in range(0, 16, 2))
        self._ow.convert_temp()
        utime.sleep_ms(750)                    # 12 bits: 750 ms (Maxim DS18B20, "Conversion time")
        return self._ow.read_temp(rom)

    def as7341(self, cell):
        return self._as7341(cell).read()

    def fluor_led(self, led, on):
        if led not in self.pins_led:
            raise NotAvailable("LED %s" % led)
        if on:                                 # one LED at a time (the chamber cross only works like that)
            for p in self.pins_led.values():
                p.value(0)
        self.pins_led[led].value(1 if on else 0)

    def opt101_V(self, input_n):
        if self._adc is None:
            c = self.cfg
            spi = machine.SPI(c.SPI_ID, baudrate=1000000, polarity=0, phase=1, sck=machine.Pin(c.PIN_SCK),
                              mosi=machine.Pin(c.PIN_MOSI), miso=machine.Pin(c.PIN_MISO))
            drdy = machine.Pin(c.PIN_DRDY, machine.Pin.IN) if c.PIN_DRDY is not None else None
            self._adc = ADS1220(spi, machine.Pin(c.PIN_CS, machine.Pin.OUT, value=1), drdy, c.ADS1220_VREF_V)
        return self._adc.read_V(input_n)

    def signal(self, pin):
        if pin not in self.pins_signal:
            raise NotAvailable("signal %s" % pin)
        return self.pins_signal[pin].value()

    def battery(self):
        """T218: DRS-480 over Modbus RTU (Waveshare TTL TO RS485 (B) on UART1); None on an instrument without it"""
        c = self.cfg
        if getattr(c, "RS485_UART", None) is None:
            return None
        if self._drs is None:
            from arl.drs_modbus import DRS
            uart = machine.UART(c.RS485_UART, c.RS485_BAUD, tx=machine.Pin(c.RS485_TX), rx=machine.Pin(c.RS485_RX),
                                timeout=10)
            d = None if c.RS485_DIR is None else machine.Pin(c.RS485_DIR, machine.Pin.OUT, value=0)
            self._drs = DRS(uart, d, sleep=utime.sleep_ms)
        return self._drs.read()

    def status_led(self, on):
        if self.pin_status_led is not None:
            self.pin_status_led.value(1 if on else 0)

    def leak(self):
        return self.pin_leak is not None and self.pin_leak.value() == self.cfg.LEAK_OPEN

    def dock(self):
        return self.pin_dock is None or self.pin_dock.value() == self.cfg.DOCK_OK

    # ------------------------------------------------------------------ system
    def watchdog_start(self, ms):
        self.wdt = machine.WDT(timeout=min(ms, 8388))

    def watchdog_feed(self):
        if self.wdt is not None:
            self.wdt.feed()

    def reset_cause(self):
        return CAUSES.get(machine.reset_cause(), "other")

    def random32(self):
        return int.from_bytes(os.urandom(4), "little")

    def serial(self):
        return "".join("%02x" % b for b in machine.unique_id())
