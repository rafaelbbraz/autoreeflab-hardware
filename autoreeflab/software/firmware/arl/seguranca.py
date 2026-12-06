# seguranca.py — intertravamentos em firmware. Valem com ou sem a central: toda bomba e todo agitador passam por aqui.
#
#  1. vazamento: laço aberto → desliga tudo e recusa ligar qualquer coisa enquanto estiver aberto;
#  2. tempo máximo por bomba: cada bomba tem um teto por tipo (config TEMPO_MAX_S) e, por dose, o tempo previsto pela
#     vazão nominal × FATOR_TEMPO + folga; passou → desliga tudo;
#  3. dose limitada pela balança: durante uma dose, a massa da célula tem um teto (alvo + tolerância); passou → desliga;
#  4. sem sinal de vida da central (o núcleo chama entrar_seguro("vida")) → desliga tudo e recusa ligar até ela voltar;
#  5. uma bomba por célula (torre.mapa.json "bombas_por_celula": 1): recusa ligar a 2ª bomba da mesma célula;
#  6. torre fora do encaixe (reed): não dosa nem pesa.
# O relé de segurança do laço corta os atuadores por fio de qualquer jeito (doc 04 §1); isto é a camada do firmware.
from arl import tempo


class Intertravamento(Exception):
    def __init__(self, motivo, msg):
        Exception.__init__(self, msg)
        self.motivo, self.msg = motivo, msg


class ErroCmd(Exception):
    """comando que não dá para fazer (codigo do contrato: formato, limite, sensor, prazo, acao_desconhecida…)"""

    def __init__(self, codigo, msg):
        Exception.__init__(self, msg)
        self.codigo, self.msg = codigo, msg


class Seguranca:
    def __init__(self, cfg, hal):
        self.cfg, self.hal = cfg, hal
        self.ligadas = {}           # canal → (ticks de quando ligou, teto em ms)
        self.agitando = {}          # célula → fração
        self.limite_massa = None    # (célula, g): teto de massa durante uma dose
        self.seguro = None          # motivo do estado seguro ("vida") ou None

    def celula_do_canal(self, canal):
        return self.cfg.CANAIS[canal][1]

    # ------------------------------------------------------------------ desligar
    def desligar_tudo(self):
        self.ligadas = {}
        self.agitando = {}
        self.limite_massa = None
        self.hal.desligar_tudo()

    def entrar_seguro(self, motivo):
        self.desligar_tudo()
        self.seguro = motivo

    def sair_seguro(self):
        self.seguro = None

    # ------------------------------------------------------------------ ligar
    def _pode_ligar(self, exige_encaixe):
        if self.hal.vazamento():
            self.desligar_tudo()
            raise Intertravamento("vazamento", "laço de vazamento aberto: nada liga")
        if self.seguro:
            raise Intertravamento(self.seguro, "em estado seguro (%s)" % self.seguro)
        if exige_encaixe and self.cfg.EXIGE_ENCAIXE and not self.hal.encaixe():
            raise Intertravamento("encaixe", "torre fora do encaixe")

    def ligar_bomba(self, canal, sentido=1, teto_ms=None):
        if canal not in self.cfg.CANAIS:
            raise ErroCmd("formato", "canal %s não existe neste instrumento" % canal)
        self._pode_ligar(True)
        cel = self.celula_do_canal(canal)
        if self.cfg.BOMBAS_POR_CELULA == 1:
            for k in self.ligadas:
                if k != canal and self.celula_do_canal(k) == cel:
                    raise Intertravamento("celula_ocupada", "bomba %d já ligada na célula %s" % (k, cel))
        teto = self.cfg.TEMPO_MAX_S[self.cfg.CANAIS[canal][2]] * 1000
        if teto_ms is not None and teto_ms < teto:
            teto = int(teto_ms)
        self.hal.bomba(canal, sentido)
        self.ligadas[canal] = (tempo.agora(), teto)

    def desligar_bomba(self, canal):
        self.hal.bomba(canal, 0)
        if canal in self.ligadas:
            del self.ligadas[canal]

    def agitador(self, celula, fracao):
        if fracao > 0:
            self._pode_ligar(False)
        self.hal.agitador(celula, fracao)
        if fracao > 0:
            self.agitando[celula] = fracao
        elif celula in self.agitando:
            del self.agitando[celula]

    def armar_massa(self, celula, teto_g):
        self.limite_massa = (celula, teto_g)

    def desarmar_massa(self):
        self.limite_massa = None

    # ------------------------------------------------------------------ vigiar (a cada passo do laço)
    def verificar(self):
        if not self.ligadas and not self.agitando:
            return
        if self.hal.vazamento():
            self.desligar_tudo()
            raise Intertravamento("vazamento", "laço de vazamento abriu")
        for canal in self.ligadas:
            t0, teto = self.ligadas[canal]
            if tempo.desde(t0) > teto:
                self.desligar_tudo()
                raise Intertravamento("tempo_bomba", "bomba %d passou do tempo máximo (%d ms)" % (canal, teto))
        if self.ligadas and self.cfg.EXIGE_ENCAIXE and not self.hal.encaixe():
            self.desligar_tudo()
            raise Intertravamento("encaixe", "torre saiu do encaixe com bomba ligada")
        if self.limite_massa is not None:
            cel, teto = self.limite_massa
            if any(self.celula_do_canal(k) == cel for k in self.ligadas):
                m = self.hal.massa_g(cel)
                if m > teto:
                    self.desligar_tudo()
                    raise Intertravamento("massa", "massa %.4f g passou do teto %.4f g da dose" % (m, teto))
