# hal_falsa.py — HAL FALSA para o PC (CPython): o firmware inteiro roda contra uma física simples, nos testes e no
# ponta a ponta com o Edge. Não vai para o Pico.
#
# Física (ESTIMADA, só para os testes terem o que medir):
#  - cada bomba ligada move massa na sua célula com a vazão do tipo (g/s, rápida de propósito para o teste não demorar);
#    o descarte tira; `fator[canal]` muda a vazão de uma mini (0 = travada, 100 = disparada);
#  - célula t: química de carbonato + borato em sistema fechado (como edge/edge/simulador.py): a amostra traz
#    alcalinidade, o KH TIT (canal 6, HCl 0,02 mol/kg) tira, o pH sai do balanço de carga; eletrodo instantâneo,
#    mV = E0 − S·(pH − 7);
#  - temperatura 25 °C, EC 53 mS/cm, ORP 352 mV; vazamento, encaixe e giro controlados pelo teste;
#  - o vigia é o machine.WDT do shim: guarda a última alimentação e diz se o Pico teria reiniciado.
import random
import machine
import utime
from arl.hal import HAL, NaoTem, ErroSensor

ALK_MAR, DIC_MAR, BT_MAR = 2.5e-3, 2.1e-3, 4.16e-4          # mol/kg, água do mar sintética (KH ≈ 7 dKH)
K1, K2, KB, KW = 10 ** -5.85, 10 ** -8.97, 10 ** -8.60, 10 ** -13.2
HCL_KH_TIT, HCL_LIMPEZA, PH_TRIS = 0.02, 0.1, 8.07
E0_MV = 4.0
VAZAO_RAPIDA = {"amostra": 4.0, "ro": 4.0, "descarte": 4.0, "hcl": 2.0, "tris": 2.0, "reagente": 0.05}


def _alc(h, dic, bt):
    return dic * (K1 * h + 2 * K1 * K2) / (h * h + K1 * h + K1 * K2) + bt * KB / (KB + h) + KW / h - h


def ph_de(alk, dic, bt):
    lo, hi = 1.0, 13.0
    for _ in range(60):
        meio = (lo + hi) / 2
        if _alc(10 ** -meio, dic, bt) > alk:
            hi = meio
        else:
            lo = meio
    return (lo + hi) / 2


class HalFalsa(HAL):
    tem_giro = True
    GIRO_MS = 400

    def __init__(self, cfg, vazao=None, semente=7):
        HAL.__init__(self, cfg)
        self.vazao = dict(VAZAO_RAPIDA, **(vazao or {}))
        self.fator = {}                       # canal → multiplicador da vazão
        celulas = cfg.CELULAS or (None,)
        self.cel = {c: {"kg": 0.0, "alk": 0.0, "dic": 0.0, "bt": 0.0, "tris": 0.0} for c in celulas}
        self.bombas = {}                      # canal → sentido
        self.agitadores = {}
        self.leds = {}
        self.vazando = False
        self.fora_do_encaixe = False
        self.giro_alvo, self.giro_t0, self.gaveta = None, None, 0
        self.temperatura = 25.0
        self.ph_sump = 8.15
        self.max_por_celula = {}              # célula → maior nº de bombas ligadas juntas (para os testes)
        self.historico = []                   # (ticks, canal, sentido)
        self.wdt = None
        self.causa = "ligou"
        self.rnd = random.Random(semente)
        self.falha_sensor = None              # nome do sensor que vai dar OSError
        self._t = utime.ticks_ms()
        self.desligar_tudo()

    # ------------------------------------------------------------------ física
    def _integrar(self):
        agora = utime.ticks_ms()
        dt = utime.ticks_diff(agora, self._t) / 1000
        self._t = agora
        if dt <= 0:
            return
        for canal, sentido in self.bombas.items():
            if sentido != 1:
                continue
            nome, cel, tipo = self.cfg.CANAIS[canal]
            if hasattr(self.cfg, "UL_S"):
                g = self.cfg.UL_S[canal] / 1000 * dt * self.fator.get(canal, 1.0)
            else:
                g = self.vazao[tipo] * dt * self.fator.get(canal, 1.0)
            c = self.cel[cel]
            if tipo == "descarte":
                f = 0.0 if c["kg"] <= g / 1000 else (c["kg"] - g / 1000) / c["kg"]
                for k in c:
                    c[k] *= f
                continue
            kg = g / 1000
            c["kg"] += kg
            if tipo == "amostra":
                c["alk"] += ALK_MAR * kg
                c["dic"] += DIC_MAR * kg
                c["bt"] += BT_MAR * kg
            elif tipo == "hcl":
                c["alk"] -= HCL_LIMPEZA * kg
            elif tipo == "tris":
                c["tris"] += 0.04 * kg
            elif canal == 6 and self.cfg.DEV == "torre":
                c["alk"] -= HCL_KH_TIT * kg

    def _sensor(self, nome):
        self._integrar()
        if self.falha_sensor == nome:
            raise ErroSensor("%s não responde (falso)" % nome)

    # ------------------------------------------------------------------ atuadores
    def bomba(self, canal, sentido):
        self._integrar()
        if canal not in self.cfg.CANAIS:
            raise NaoTem("bomba %s" % canal)
        if sentido:
            self.bombas[canal] = sentido
        elif canal in self.bombas:
            del self.bombas[canal]
        self.historico.append((utime.ticks_ms(), canal, sentido))
        por = {}
        for k in self.bombas:
            c = self.cfg.CANAIS[k][1]
            por[c] = por.get(c, 0) + 1
        for c, n in por.items():
            self.max_por_celula[c] = max(self.max_por_celula.get(c, 0), n)

    def agitador(self, celula, fracao):
        if celula not in self.cfg.PINO_AGITADOR:
            raise NaoTem("agitador da célula %s" % celula)
        self.agitadores[celula] = fracao

    def led(self, celula, ligado):
        self.leds[celula] = ligado

    def girar_para(self, gaveta):
        self.giro_alvo, self.giro_t0 = gaveta, utime.ticks_ms()

    def giro(self):
        if self.giro_alvo is not None:
            if utime.ticks_diff(utime.ticks_ms(), self.giro_t0) < self.GIRO_MS:
                return (None, False)
            self.gaveta, self.giro_alvo = self.giro_alvo, None
        return (self.gaveta, not self.fora_do_encaixe)

    def desligar_tudo(self):
        self._integrar()
        for k in list(self.bombas):
            self.historico.append((utime.ticks_ms(), k, 0))
        self.bombas = {}
        self.agitadores = {}
        self.leds = {}

    def ligados(self):
        return bool(self.bombas) or any(v > 0 for v in self.agitadores.values())

    # ------------------------------------------------------------------ sensores
    def massa_g(self, celula):
        self._sensor("balanca")
        return self.cel[celula]["kg"] * 1000 + self.rnd.gauss(0, 0.0003)

    def ph_real(self, celula="t"):
        c = self.cel[celula]
        if c["kg"] <= 1e-6:
            return 7.0
        if c["tris"] > 0 and c["alk"] == 0:
            return PH_TRIS
        return ph_de(c["alk"] / c["kg"], c["dic"] / c["kg"], c["bt"] / c["kg"])

    def ph_mV(self, celula):
        self._sensor("ph")
        ph = self.ph_sump if celula is None else self.ph_real(celula)
        return E0_MV - 59.16 * (self.temperatura + 273.15) / 298.15 * (ph - 7.0)

    def temperatura_C(self, celula):
        self._sensor("temperatura")
        return self.temperatura

    def ec_mS(self):
        self._sensor("ec")
        return 53.0

    def orp_mV(self):
        self._sensor("orp")
        return 352.0

    def as7341(self, celula):
        self._sensor("as7341")
        base = {"f1": 812, "f2": 2301, "f3": 4410, "f4": 6120, "f5": 8034, "f6": 9850, "f7": 12011, "f8": 18342,
                "clear": 30210, "nir": 1530}
        return dict(base)

    def led_fluor(self, led, ligado):
        self.leds[led] = ligado

    def opt101_V(self, entrada):
        """escuro ~5 mV; com o LED do método aceso, soma o sinal (o rubi entra no "chl")"""
        self._sensor("ads1220")
        led = {0: "uv", 1: "azul"}[entrada]
        return 0.005 + (({0: 0.42, 1: 0.31}[entrada]) if self.leds.get(led) else 0.0)

    def vazamento(self):
        return self.vazando

    def encaixe(self):
        return self.giro()[1]

    # ------------------------------------------------------------------ sistema
    def watchdog_iniciar(self, ms):
        self.wdt = machine.WDT(timeout=ms)

    def watchdog_alimentar(self):
        if self.wdt:
            self.wdt.feed()

    def causa_reinicio(self):
        return self.causa

    def aleatorio32(self):
        return random.getrandbits(32)

    def serie(self):
        return "FALSO-%s" % self.cfg.DEV.upper()
