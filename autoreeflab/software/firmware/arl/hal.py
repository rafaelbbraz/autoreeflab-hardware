# hal.py — camada de hardware abstrata. O núcleo e as ações só falam com isto; quem toca no pino é a implementação:
#   hal_pico.HalPico   o Pico W de verdade (MicroPython)
#   hal_falsa.HalFalsa o PC (CPython), com uma física simples para os testes e o ponta a ponta com o Edge
# Nada aqui decide segurança: os intertravamentos ficam em seguranca.py, por cima da HAL.


class NaoTem(Exception):
    """sensor ou atuador que este instrumento não tem"""


class ErroSensor(OSError):
    """leitura que falhou (I2C sem resposta, sensor sem calibração…)"""


class HAL:
    tem_giro = False

    def __init__(self, cfg):
        self.cfg = cfg

    def iniciar(self):
        """deixa tudo desligado (as saídas já nascem em 0 pelos pull-downs, doc 04 §4)"""
        self.desligar_tudo()

    # ------------------------------------------------------------------ atuadores
    def bomba(self, canal, sentido):
        """sentido: 1 frente, -1 ré, 0 solta"""
        raise NaoTem("bomba")

    def agitador(self, celula, fracao):
        raise NaoTem("agitador")

    def led(self, celula, ligado):
        raise NaoTem("led")

    def girar_para(self, gaveta):
        raise NaoTem("giro")

    def giro(self):
        """(gaveta na frente ou None, parado no encaixe)"""
        return (None, self.encaixe())

    def desligar_tudo(self):
        pass

    # ------------------------------------------------------------------ sensores
    def massa_g(self, celula):
        raise NaoTem("balança")

    def ph_mV(self, celula):
        raise NaoTem("pH")

    def temperatura_C(self, celula):
        raise NaoTem("temperatura")

    def ec_mS(self):
        raise NaoTem("EC")

    def orp_mV(self):
        raise NaoTem("ORP")

    def as7341(self, celula):
        """{f1…f8, clear, nir}: contagens brutas"""
        raise NaoTem("AS7341")

    def led_fluor(self, led, ligado):
        """fluorímetro: acende/apaga um LED de excitação ("uv" ou "azul")"""
        raise NaoTem("LED do fluorímetro")

    def opt101_V(self, entrada):
        """fluorímetro: tensão do OPT101 na entrada do ADS1220, em volts"""
        raise NaoTem("ADS1220")

    def vazamento(self):
        """True = laço de vazamento aberto"""
        return False

    def encaixe(self):
        """True = torre no encaixe (ou instrumento sem giro)"""
        return True

    # ------------------------------------------------------------------ sistema
    def watchdog_iniciar(self, ms):
        pass

    def watchdog_alimentar(self):
        pass

    def causa_reinicio(self):
        return "desconhecida"

    def aleatorio32(self):
        return 0

    def serie(self):
        return "sem-serie"
