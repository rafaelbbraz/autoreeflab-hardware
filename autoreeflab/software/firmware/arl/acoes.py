# acoes.py — as ações do contrato em cada instrumento. Cada método recebe `args` (já com CRC e formato da linha
# conferidos) e devolve `res` ou (`res`, célula). Tel/evt vão por self.n.emitir(). Tudo que liga algo passa por
# self.seg (intertravamentos) e toda espera é self.n.esperar() (continua vigiando e atendendo a rede).
from arl import tempo
from arl.seguranca import ErroCmd, Intertravamento
from arl.nucleo import r4


def _num(a, nome, minimo, maximo, obrigatorio=True, padrao=None, inteiro=False):
    v = a.get(nome, padrao)
    if v is None:
        if obrigatorio:
            raise ErroCmd("formato", "falta %s" % nome)
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or (inteiro and not isinstance(v, int)):
        raise ErroCmd("formato", "%s não é número" % nome)
    if not minimo <= v <= maximo:
        raise ErroCmd("limite", "%s = %s fora de %s–%s" % (nome, v, minimo, maximo))
    return v


class Acoes:
    def __init__(self, n):
        self.n, self.cfg, self.hal, self.seg = n, n.cfg, n.hal, n.seg

    def parar(self, a):
        self.seg.desligar_tudo()
        return {}

    def _canais_ler(self, a):
        canais = a.get("canais")
        if not isinstance(canais, list) or not canais:
            raise ErroCmd("formato", "ler precisa de canais")
        for c in canais:
            if c not in self.cfg.LEITURAS:
                raise ErroCmd("formato", "canal de leitura %s não existe em %s" % (c, self.cfg.DEV))
        return canais

    def _as7341(self, dados, cel):
        for k, v in self.hal.as7341(cel).items():
            dados["as7341_" + k] = v


# ====================================================================================================== torre
class AcoesTorre(Acoes):
    """torre dupla: células t (titulação) e c (cor); dose por massa na balança da célula."""

    def _celula(self, a):
        c = a.get("celula")
        if c not in self.cfg.CELULAS:
            raise ErroCmd("formato", "celula tem de ser t ou c")
        return c

    def _canal(self, a, cel, padrao=None):
        k = a.get("canal", padrao)
        if not isinstance(k, int) or isinstance(k, bool) or k not in self.cfg.CANAIS:
            raise ErroCmd("formato", "canal %s não existe na torre" % k)
        if self.cfg.CANAIS[k][1] != cel:
            raise ErroCmd("formato", "canal %d é da célula %s, não da %s" % (k, self.cfg.CANAIS[k][1], cel))
        return k

    def _massa(self, cel):
        if self.cfg.EXIGE_ENCAIXE and not self.hal.encaixe():
            raise Intertravamento("encaixe", "torre fora do encaixe: não pesa")
        return self.hal.massa_g(cel)

    def _bombear(self, cel, k, alvo, tol):
        """dose gravimétrica (monitor-diy/firmware_pico/bombas.py): contínua até FRACAO_ABERTA do alvo, depois pulsos
        lendo a balança. Teto de massa armado na segurança (alvo + tol) e teto de tempo por bomba. Devolve a massa real."""
        cfg = self.cfg
        m0 = self._massa(cel)
        if m0 + alvo > cfg.MASSA_MAX_G:
            raise ErroCmd("limite", "a célula %s passaria de %.1f g (tem %.2f g)" % (cel, cfg.MASSA_MAX_G, m0))
        tipo = cfg.CANAIS[k][2]
        teto_ms = (cfg.FATOR_TEMPO * alvo / cfg.VAZAO_NOMINAL_G_S[tipo] + cfg.FOLGA_TEMPO_S) * 1000
        self.seg.armar_massa(cel, m0 + alvo + tol)
        try:
            self.seg.ligar_bomba(k, 1, teto_ms)
            while self._massa(cel) - m0 < alvo * cfg.FRACAO_ABERTA:
                self.n.esperar(cfg.PERIODO_MS)
            self.seg.desligar_bomba(k)
            self.n.esperar(cfg.ASSENTAR_MS)
            pulsos = 0
            while self._massa(cel) - m0 < alvo - tol / 2:
                if pulsos >= cfg.MAX_PULSOS:
                    raise ErroCmd("limite", "dose incompleta no canal %d: %.4f de %.4f g em %d pulsos"
                                  % (k, self._massa(cel) - m0, alvo, pulsos))
                self.seg.ligar_bomba(k, 1, teto_ms)
                self.n.esperar(cfg.PULSO_MS)
                self.seg.desligar_bomba(k)
                self.n.esperar(cfg.ASSENTAR_MS)
                pulsos += 1
        finally:
            self.seg.desligar_bomba(k)
            self.seg.desarmar_massa()
        real = self._massa(cel) - m0
        if real > alvo + tol:
            raise ErroCmd("limite", "dose de %.4f g no canal %d passou de %.4f ± %.4f g" % (real, k, alvo, tol))
        return real

    def _esvaziar(self, cel, deixar_g):
        cfg = self.cfg
        k = cfg.DESCARTE[cel]
        m = self._massa(cel)
        if m <= deixar_g + cfg.ESVAZIA_TOL_G:
            return m
        self.seg.ligar_bomba(k, 1)
        try:
            ultimo, t_ult = m, tempo.agora()
            while m > deixar_g + cfg.ESVAZIA_TOL_G:
                self.n.esperar(cfg.PERIODO_MS)
                m = self._massa(cel)
                if m < ultimo - 0.05:
                    ultimo, t_ult = m, tempo.agora()
                elif tempo.desde(t_ult) > cfg.ESVAZIA_PARADO_S * 1000:
                    break            # a massa parou de cair: a sucção chegou no fundo
        finally:
            self.seg.desligar_bomba(k)
        return self._massa(cel)

    def _agitar_por(self, cel, rpm, s):
        self.seg.agitador(cel, min(1.0, rpm / self.cfg.RPM_MAX))
        try:
            self.n.esperar(s * 1000)
        finally:
            self.seg.agitador(cel, 0)

    # ------------------------------------------------------------------ ações
    def dosar(self, a):
        cel = self._celula(a)
        k = self._canal(a, cel)
        if "massa_g" not in a:
            raise ErroCmd("formato", "na torre a dose é por massa (massa_g)")
        alvo = _num(a, "massa_g", 0.0001, 50)
        tol = max(self.cfg.TOL_DOSE_G, self.cfg.TOL_DOSE_REL * alvo)
        real = r4(self._bombear(cel, k, alvo, tol))
        self.n.emitir("evt", {"celula": cel, "t_ms": self.n.t_ms(), "evento": "dose_fim", "dados": {"canal": k, "massa_g": real}})
        return {"massa_g": real, "canal": k}, cel

    def lavar(self, a):
        cel = self._celula(a)
        ciclos = _num(a, "ciclos", 1, 10, inteiro=True)
        acido = a.get("acido") is True
        cfg = self.cfg
        for i in range(ciclos):
            self._esvaziar(cel, 0)
            k = cfg.HCL[cel] if acido and i == 0 else cfg.RO[cel]
            self._bombear(cel, k, cfg.LAVAR_G, cfg.LAVAR_G * 0.2)
            self._agitar_por(cel, cfg.LAVAR_RPM, cfg.LAVAR_AGITA_S)
            self._esvaziar(cel, 0)
        return {"ciclos": ciclos, "massa_g": r4(self._massa(cel))}, cel

    def esvaziar(self, a):
        cel = self._celula(a)
        deixar = _num(a, "deixar_mL", 0, 50, obrigatorio=False, padrao=0)
        return {"massa_g": r4(self._esvaziar(cel, deixar * self.cfg.G_POR_ML))}, cel

    def agitar(self, a):
        cel = self._celula(a)
        rpm = _num(a, "rpm", 0, 1500, inteiro=True)
        s = _num(a, "s", 0, 3600, obrigatorio=False)
        if s:
            self._agitar_por(cel, rpm, s)
        else:
            self.seg.agitador(cel, min(1.0, rpm / self.cfg.RPM_MAX))   # fica ligado; o seguro desliga
        return {"rpm": rpm}, cel

    def purgar(self, a):
        cel = self._celula(a)
        vezes = _num(a, "vezes", 1, 5, inteiro=True)
        k = self._canal(a, cel, self.cfg.AMOSTRA[cel])
        for _ in range(vezes):
            m0 = self._massa(cel)
            self._bombear(cel, k, self.cfg.PURGA_G, self.cfg.PURGA_G * 0.2)
            self._esvaziar(cel, m0)
        return {"vezes": vezes, "canal": k}, cel

    def girar(self, a):
        g = _num(a, "gaveta", 0, self.cfg.N_GAVETAS - 1, inteiro=True)
        if self.seg.ligadas:
            raise Intertravamento("celula_ocupada", "bomba ligada: não gira")
        self.seg._pode_ligar(False)
        self.hal.girar_para(g)
        t0 = tempo.agora()
        while self.hal.giro() != (g, True):
            if tempo.desde(t0) > self.cfg.GIRO_MAX_S * 1000:
                raise ErroCmd("prazo", "giro não chegou na gaveta %d" % g)
            self.n.esperar(self.cfg.PERIODO_MS)
        self.n.emitir("evt", {"t_ms": self.n.t_ms(), "evento": "giro_fim", "dados": {"gaveta": g}})
        return {"gaveta": g}

    def ler(self, a):
        canais = self._canais_ler(a)
        cel = a.get("celula")
        if cel is not None and cel not in self.cfg.CELULAS:
            raise ErroCmd("formato", "celula tem de ser t ou c")
        dados = {}
        for c in canais:
            if c in self.cfg.SENSOR_DA_CELULA and cel is None:
                raise ErroCmd("formato", "ler %s na torre precisa da celula" % c)
            if c == "ph":
                if cel != self.cfg.PH_SO_NA:
                    raise ErroCmd("formato", "o pH só existe na célula %s" % self.cfg.PH_SO_NA)
                dados["ph_mV"] = round(self.hal.ph_mV(cel), 2)
            elif c == "temperatura":
                dados["temperatura_C"] = round(self.hal.temperatura_C(cel), 2)
            elif c == "massa":
                dados["massa_g"] = r4(self._massa(cel))
            elif c == "as7341":
                self._as7341(dados, cel)
            elif c == "ec":
                dados["ec_mS"] = round(self.hal.ec_mS(), 3)
        tel = {"t_ms": self.n.t_ms(), "dados": dados}
        if cel is not None:
            tel["celula"] = cel
        self.n.emitir("tel", tel)
        return {}, cel


# ====================================================================================================== sondas
class AcoesSondas(Acoes):
    """sondas do sump: só lê (pH, ORP, temperatura). Sem célula."""

    def ler(self, a):
        if "celula" in a:
            raise ErroCmd("formato", "celula só existe na torre")
        dados = {}
        for c in self._canais_ler(a):
            if c == "ph":
                dados["ph_mV"] = round(self.hal.ph_mV(None), 2)
            elif c == "orp":
                dados["orp_mV"] = round(self.hal.orp_mV(), 1)
            elif c == "temperatura":
                dados["temperatura_C"] = round(self.hal.temperatura_C(None), 2)
        self.n.emitir("tel", {"t_ms": self.n.t_ms(), "dados": dados})
        return {}


# ====================================================================================================== fluorímetro
class AcoesFluorimetro(Acoes):
    """fluorímetro: 5 minis numa cubeta; dose por volume (tempo × vazão calibrada)."""

    def __init__(self, n):
        Acoes.__init__(self, n)
        self.volume_uL = 0.0          # estimado pela soma das doses (sem balança)

    def _canal(self, a, padrao=None):
        k = a.get("canal", padrao)
        if not isinstance(k, int) or isinstance(k, bool) or k not in self.cfg.CANAIS:
            raise ErroCmd("formato", "canal %s não existe no fluorímetro (1–%d)" % (k, len(self.cfg.CANAIS)))
        return k

    def _bombear_uL(self, k, uL):
        if self.cfg.CANAIS[k][2] != "descarte" and self.volume_uL + uL > self.cfg.VOLUME_MAX_UL:
            raise ErroCmd("limite", "a cubeta passaria de %d µL" % self.cfg.VOLUME_MAX_UL)
        ms = uL / self.cfg.UL_S[k] * 1000
        self.seg.ligar_bomba(k, 1, self.cfg.FATOR_TEMPO * ms + self.cfg.FOLGA_TEMPO_S * 1000)
        try:
            self.n.esperar(ms)
        finally:
            self.seg.desligar_bomba(k)
        self.volume_uL += uL

    def _esvaziar(self):
        k = self.cfg.DESCARTE[None]
        self.seg.ligar_bomba(k, 1)
        try:
            self.n.esperar(min(self.cfg.ESVAZIAR_S, self.cfg.TEMPO_MAX_S["descarte"] - 1) * 1000)
        finally:
            self.seg.desligar_bomba(k)
        self.volume_uL = 0.0

    def dosar(self, a):
        k = self._canal(a)
        if "volume_uL" not in a:
            raise ErroCmd("formato", "no fluorímetro a dose é por volume (volume_uL)")
        uL = _num(a, "volume_uL", 0.1, 50000)
        self._bombear_uL(k, uL)
        self.n.emitir("evt", {"t_ms": self.n.t_ms(), "evento": "dose_fim", "dados": {"canal": k, "volume_uL": uL}})
        return {"volume_uL": uL, "canal": k}

    def lavar(self, a):
        ciclos = _num(a, "ciclos", 1, 10, inteiro=True)
        for _ in range(ciclos):
            self._esvaziar()
            self._bombear_uL(self.cfg.RO[None], self.cfg.LAVAR_UL)
            self._esvaziar()
        return {"ciclos": ciclos}

    def esvaziar(self, a):
        self._esvaziar()
        return {}

    def purgar(self, a):
        vezes = _num(a, "vezes", 1, 5, inteiro=True)
        k = self._canal(a, self.cfg.AMOSTRA[None])
        for _ in range(vezes):
            self._bombear_uL(k, 500)
            self._esvaziar()
        return {"vezes": vezes, "canal": k}

    def ler(self, a):
        """cada método: escuro (LED apagado) → LED aceso → leitura; sinal = aceso − escuro. Um LED por vez."""
        dados = {}
        for c in self._canais_ler(a):
            led, ent = self.cfg.METODOS[c]
            escuro = self.hal.opt101_V(ent)
            self.hal.led_fluor(led, True)
            try:
                self.n.esperar(self.cfg.LEITURA_LED_MS)
                aceso = self.hal.opt101_V(ent)
            finally:
                self.hal.led_fluor(led, False)
            dados[c + "_V"] = round(aceso, 6)
            dados[c + "_escuro_V"] = round(escuro, 6)
            dados[c + "_sinal_V"] = round(aceso - escuro, 6)
        self.n.emitir("tel", {"t_ms": self.n.t_ms(), "dados": dados})
        return {}


ACOES = {"torre": AcoesTorre, "sondas": AcoesSondas, "fluorimetro": AcoesFluorimetro}
