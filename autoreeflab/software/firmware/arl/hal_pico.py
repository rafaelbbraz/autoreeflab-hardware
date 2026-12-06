# hal_pico.py — HAL real do Raspberry Pi Pico W (RP2040, MicroPython). NÃO testada em placa (não há placa nesta
# rodada): os testes no PC só importam e exercitam com um I2C falso (tests/test_hal_pico.py).
#
# Pinos e endereços vêm do arquivo de configuração do instrumento (config_torre.py, config_sondas.py,
# config_fluorimetro.py), com as fontes lá. Aqui só a ligação:
#  - minis: MCP23017 → DRV8833 (2 bits por mini, config_torre.mcp_do_canal), ou DRV8833 direto em GPIO (PINOS_MINI);
#  - fluorímetro: ADS1220 por SPI (2 OPT101) e um pino por fonte de corrente de LED (PINO_LED);
#  - balança e AS7341 de cada célula atrás do TCA9548A (canal da célula); EZO-pH/EC/ORP no barramento principal;
#  - DS18B20 por 1-Wire (módulos `onewire` e `ds18x20` do MicroPython, porta rp2);
#  - agitadores por PWM num MOSFET; vazamento e encaixe são entradas com pull-up;
#  - vigia: machine.WDT (rp2: no máximo 8388 ms, documentação do MicroPython, machine.WDT).
import os
import json
import machine
import utime
from arl.hal import HAL, NaoTem, ErroSensor
from arl.drivers.mcp23017 import MCP23017
from arl.drivers import drv8833
from arl.drivers.tca9548a import TCA9548A
from arl.drivers.nau7802 import NAU7802
from arl.drivers.as7341 import AS7341
from arl.drivers.ezo import EZO
from arl.drivers.ads1220 import ADS1220
from arl.config_torre import mcp_do_canal

ARQ_CAL = "cal.json"          # calibração das balanças: {"t": {"zero": contas, "g_por_conta": x}, "c": {...}}
CAUSAS = {getattr(machine, "PWRON_RESET", 1): "ligou", getattr(machine, "WDT_RESET", 3): "vigia",
          getattr(machine, "SOFT_RESET", 5): "soft", getattr(machine, "HARD_RESET", 6): "hard"}


class HalPico(HAL):
    tem_giro = False             # a torre gira à mão (config PINO_GIRO = None)

    def __init__(self, cfg, i2c=None):
        HAL.__init__(self, cfg)
        self.i2c = i2c or machine.I2C(cfg.I2C_ID, sda=machine.Pin(cfg.PINO_SDA), scl=machine.Pin(cfg.PINO_SCL),
                                      freq=cfg.I2C_FREQ)
        self.mcp = [MCP23017(self.i2c, e) for e in getattr(cfg, "MCP23017", ())]
        self.tca = TCA9548A(self.i2c, cfg.TCA9548A) if getattr(cfg, "TCA9548A", None) else None
        self.pwm = {}
        for cel, pino in cfg.PINO_AGITADOR.items():
            p = machine.PWM(machine.Pin(pino, machine.Pin.OUT, value=0))
            p.freq(cfg.AGITA_PWM_HZ)
            p.duty_u16(0)
            self.pwm[cel] = p
        self.led_uv = machine.Pin(cfg.PINO_LED_UV, machine.Pin.OUT, value=0) if getattr(cfg, "PINO_LED_UV", None) else None
        self.p_mini = {k: (machine.Pin(a, machine.Pin.OUT, value=0), machine.Pin(b, machine.Pin.OUT, value=0))
                       for k, (a, b) in getattr(cfg, "PINOS_MINI", {}).items()}
        self.p_led = {n: machine.Pin(p, machine.Pin.OUT, value=0) for n, p in getattr(cfg, "PINO_LED", {}).items()}
        self._adc = None
        self.p_vaz = machine.Pin(cfg.PINO_VAZAMENTO, machine.Pin.IN, machine.Pin.PULL_UP) if cfg.PINO_VAZAMENTO is not None else None
        self.p_enc = machine.Pin(cfg.PINO_ENCAIXE, machine.Pin.IN, machine.Pin.PULL_UP) if cfg.PINO_ENCAIXE is not None else None
        self.wdt = None
        self._balanca, self._as = {}, {}
        self._ezo = {}
        self._ow = None
        self.cal = self._ler_cal()

    # ------------------------------------------------------------------ apoio
    def _sel(self, cel):
        if self.tca is None:
            return lambda: None
        n = self.cfg.TCA_CANAL[cel]
        return lambda: self.tca.canal(n)

    def _ler_cal(self):
        try:
            with open(ARQ_CAL) as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def calibrar_balanca(self, cel, gramas=None):
        """pelo REPL: calibrar_balanca('t') com a célula vazia (zero); depois calibrar_balanca('t', 20.0) com um peso
        conhecido em cima. Grava cal.json. (Não há ação de calibração no contrato: pendência do README.)"""
        n = self._nau(cel)
        c = self.cal.get(cel, {})
        if gramas is None:
            c["zero"] = n.media(16)
        else:
            c["g_por_conta"] = gramas / (n.media(16) - c["zero"])
        self.cal[cel] = c
        with open(ARQ_CAL, "w") as f:
            json.dump(self.cal, f)
        return c

    def _nau(self, cel):
        if cel not in self._balanca:
            self._balanca[cel] = NAU7802(self.i2c, self._sel(cel))
        return self._balanca[cel]

    def _as7341(self, cel):
        if cel not in self._as:
            self._as[cel] = AS7341(self.i2c, self._sel(cel))
        return self._as[cel]

    def _ez(self, end):
        if end not in self._ezo:
            self._ezo[end] = EZO(self.i2c, end)
        return self._ezo[end]

    # ------------------------------------------------------------------ atuadores
    def bomba(self, canal, sentido):
        if canal not in self.cfg.CANAIS:
            raise NaoTem("bomba %s" % canal)
        if canal in self.p_mini:              # DRV8833 direto no Pico
            n1, n2 = drv8833._NIVEIS[sentido]
            a, b = self.p_mini[canal]
            a.value(n1)
            b.value(n2)
            return
        chip, porta, b1, b2 = mcp_do_canal(canal, len(self.mcp))
        drv8833.mini(self.mcp[chip], porta, b1, b2, sentido)

    def agitador(self, celula, fracao):
        if celula not in self.pwm:
            raise NaoTem("agitador da célula %s" % celula)
        self.pwm[celula].duty_u16(int(max(0.0, min(1.0, fracao)) * 65535))

    def led(self, celula, ligado):
        if self.led_uv is not None:
            self.led_uv.value(1 if ligado else 0)
        else:
            self._as7341(celula).led(ligado)

    def desligar_tudo(self):
        erro = None
        for m in self.mcp:                     # todas as minis soltas (IN 0/0)
            try:
                m.zerar()
            except OSError as e:
                erro = e
        for a, b in self.p_mini.values():
            a.value(0)
            b.value(0)
        for p in self.p_led.values():
            p.value(0)
        for p in self.pwm.values():
            p.duty_u16(0)
        if self.led_uv is not None:
            self.led_uv.value(0)
        if erro is not None:
            raise ErroSensor("I2C ao desligar as minis: %s" % erro)

    # ------------------------------------------------------------------ sensores
    def massa_g(self, celula):
        c = self.cal.get(celula)
        if not c or "g_por_conta" not in c:
            raise ErroSensor("balança da célula %s sem calibração (cal.json)" % celula)
        return (self._nau(celula).media(4) - c["zero"]) * c["g_por_conta"]

    def ph_mV(self, celula):
        # PENDENTE (README): o EZO-pH dá pH, não mV. mV pela inclinação de Nernst na temperatura (ESTIMADO).
        ph = self._ez(self.cfg.EZO_PH).ler()
        t = 25.0
        return self.cfg.PH_E0_MV - 59.16 * (t + 273.15) / 298.15 * (ph - 7.0)

    def orp_mV(self):
        return self._ez(self.cfg.EZO_ORP).ler()

    def ec_mS(self):
        return self._ez(self.cfg.EZO_EC).ler() / 1000.0          # o EZO-EC dá µS/cm

    def temperatura_C(self, celula):
        if getattr(self.cfg, "EZO_RTD", None):          # sondas do sump: PT-1000 no EZO-RTD (C4)
            return self._ez(self.cfg.EZO_RTD).ler()
        import onewire
        import ds18x20
        if self._ow is None:
            self._ow = ds18x20.DS18X20(onewire.OneWire(machine.Pin(self.cfg.PINO_ONEWIRE)))
            self._roms = self._ow.scan()
        if not self._roms:
            raise ErroSensor("nenhum DS18B20 no 1-Wire")
        rom = self.cfg.DS18B20_ROM.get(celula)
        if rom is None:
            ordem = list(self.cfg.DS18B20_ROM)
            i = ordem.index(celula) if celula in ordem else 0
            rom = self._roms[min(i, len(self._roms) - 1)]
        elif isinstance(rom, str):
            rom = bytes(int(rom[i:i + 2], 16) for i in range(0, 16, 2))
        self._ow.convert_temp()
        utime.sleep_ms(750)                    # 12 bits: 750 ms (Maxim DS18B20, "Conversion time")
        return self._ow.read_temp(rom)

    def as7341(self, celula):
        return self._as7341(celula).ler()

    def led_fluor(self, led, ligado):
        if led not in self.p_led:
            raise NaoTem("LED %s" % led)
        if ligado:                             # um LED por vez (a cruz da câmara só funciona assim)
            for p in self.p_led.values():
                p.value(0)
        self.p_led[led].value(1 if ligado else 0)

    def opt101_V(self, entrada):
        if self._adc is None:
            c = self.cfg
            spi = machine.SPI(c.SPI_ID, baudrate=1000000, polarity=0, phase=1, sck=machine.Pin(c.PINO_SCK),
                              mosi=machine.Pin(c.PINO_MOSI), miso=machine.Pin(c.PINO_MISO))
            drdy = machine.Pin(c.PINO_DRDY, machine.Pin.IN) if c.PINO_DRDY is not None else None
            self._adc = ADS1220(spi, machine.Pin(c.PINO_CS, machine.Pin.OUT, value=1), drdy, c.ADS1220_VREF_V)
        return self._adc.ler_V(entrada)

    def vazamento(self):
        return self.p_vaz is not None and self.p_vaz.value() == self.cfg.VAZAMENTO_ABERTO

    def encaixe(self):
        return self.p_enc is None or self.p_enc.value() == self.cfg.ENCAIXE_OK

    # ------------------------------------------------------------------ sistema
    def watchdog_iniciar(self, ms):
        self.wdt = machine.WDT(timeout=min(ms, 8388))

    def watchdog_alimentar(self):
        if self.wdt is not None:
            self.wdt.feed()

    def causa_reinicio(self):
        return CAUSAS.get(machine.reset_cause(), "outra")

    def aleatorio32(self):
        return int.from_bytes(os.urandom(4), "little")

    def serie(self):
        return "".join("%02x" % b for b in machine.unique_id())
