"""Shim do `machine` do MicroPython para o PC. SÓ PARA O PC. O firmware real usa a HAL do Pico (hal_pico.py); no PC
quem trabalha é a HAL falsa, que não toca nestas classes. Elas existem para o hal_pico.py poder ser IMPORTADO nos
testes (confere sintaxe e nomes) sem placa."""
import utime

PWRON_RESET, WDT_RESET, SOFT_RESET, HARD_RESET = 1, 3, 5, 6
_causa = PWRON_RESET


def reset_cause():
    return _causa


def reset():
    raise SystemExit("machine.reset() no PC")


def unique_id():
    return b"\x00\x11\x22\x33\x44\x55\x66\x77"


class Pin:
    IN, OUT, PULL_UP, PULL_DOWN = 0, 1, 1, 2

    def __init__(self, n, modo=0, pull=None, value=None):
        self.n, self.modo, self.pull = n, modo, pull
        self._v = value if value is not None else (1 if pull == Pin.PULL_UP else 0)

    def value(self, v=None):
        if v is None:
            return self._v
        self._v = 1 if v else 0

    def on(self):
        self._v = 1

    def off(self):
        self._v = 0


class SPI:
    """SPI falso: guarda o que foi escrito; read() devolve `resposta` (para o teste do ADS1220)."""
    def __init__(self, id=0, baudrate=1000000, polarity=0, phase=0, sck=None, mosi=None, miso=None):
        self.id, self.baudrate, self.polarity, self.phase = id, baudrate, polarity, phase
        self.escritas = []
        self.resposta = b"\x00\x00\x00"

    def write(self, buf):
        self.escritas.append(bytes(buf))

    def read(self, n, *_):
        return self.resposta[:n]


class PWM:
    def __init__(self, pino, freq=1000, duty_u16=0):
        self.pino, self._f, self._d = pino, freq, duty_u16

    def freq(self, f=None):
        if f is None:
            return self._f
        self._f = f

    def duty_u16(self, d=None):
        if d is None:
            return self._d
        self._d = d


class I2C:
    def __init__(self, n, scl=None, sda=None, freq=100_000):
        self.n = n

    def scan(self):
        return []

    def writeto(self, end, buf):
        raise OSError(19, "sem I2C no PC")

    def readfrom(self, end, n):
        raise OSError(19, "sem I2C no PC")

    def writeto_mem(self, end, reg, buf):
        raise OSError(19, "sem I2C no PC")

    def readfrom_mem(self, end, reg, n):
        raise OSError(19, "sem I2C no PC")


class WDT:
    """Vigia falso: guarda a última alimentação. expirou() diz se o Pico teria reiniciado."""
    ultimo = None

    def __init__(self, id=0, timeout=8000):
        if timeout > 8388:
            raise ValueError("RP2040: timeout máximo 8388 ms")
        self.timeout = timeout
        self.alimentacoes = 0
        self._t = utime.ticks_ms()
        self.maior_intervalo = 0
        WDT.ultimo = self

    def feed(self):
        agora = utime.ticks_ms()
        self.maior_intervalo = max(self.maior_intervalo, utime.ticks_diff(agora, self._t))
        self._t = agora
        self.alimentacoes += 1

    def expirou(self):
        return utime.ticks_diff(utime.ticks_ms(), self._t) > self.timeout
