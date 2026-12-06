# avisos.py — lógica do Pico W dos avisos da central de energia (T209). Sem rede e sem pinos aqui dentro: tudo o que
# fala com o mundo entra por funções (ler, agora, para_tela, para_nuvem, rede), então o mesmo código roda no Pico e
# nos testes do PC com relógio falso.
#
# O que faz:
#  1. lê os 4 sinais (falta de luz, bateria baixa, relé cortado, vazamento) e só aceita uma mudança depois de FIRME
#     leituras iguais seguidas;
#  2. cada mudança vira um aviso {sinal, ativo, seq} na fila; a fila vai para a TELA (o Edge) até ela confirmar;
#  3. se há aviso ATIVO sem confirmação há TELA_CALADA_MS, o Pico troca para o Wi-Fi da casa e manda a fila direto para
#     a NUVEM (o Core avisa o celular); entregue, volta à rede da tela e tenta a tela de novo a cada VOLTA_LAB_MS;
#  4. o aviso que volta ao normal também é mandado (a tela e a nuvem sabem que passou);
#  5. (T218) a cada BATERIA_MS lê a DRS por Modbus (bateria(), opcional) e manda a leitura à tela na mesma mensagem dos
#     avisos; a tela conta a carga e o tempo que resta (Edge: edge/bateria.py). Leitura que não chegou não trava nada.
# A cigarra e as luzes da porta NÃO dependem disto: são ligadas por fio (T208).
from arl import tempo as _tempo


class Avisador:
    def __init__(self, cfg, ler, para_tela, para_nuvem, rede, agora=None, desde=None, bateria=None):
        self.cfg = cfg
        self.ler = ler                      # ler(pino) -> 0/1
        self.para_tela = para_tela          # para_tela(lista de avisos) -> True se a tela confirmou
        self.para_nuvem = para_nuvem        # para_nuvem(lista de avisos) -> True se a nuvem aceitou
        self.rede = rede                    # rede("lab" | "casa") -> troca o Wi-Fi
        self.agora = agora or _tempo.agora
        self.desde = desde or (lambda t: _tempo.desde(t))
        self.estado = {n: False for n in cfg.SINAIS}            # alarme aceito (depois do repique)
        self.candidato = {n: (False, 0) for n in cfg.SINAIS}    # (valor, quantas leituras seguidas)
        self.fila = []                                          # avisos ainda não confirmados
        self.seq = 0
        self.ult_tela = self.agora()                            # última vez que a tela respondeu
        self.ult_envio = None
        self.na_casa = None                                     # instante em que passou para o Wi-Fi da casa
        self.rede_atual = "lab"
        self.bateria = bateria              # bateria() -> dict da DRS (drs_modbus.DRS.ler) ou None
        self.ult_bateria = None
        self.leitura = None                 # última leitura da bateria ainda não entregue à tela

    def _alarme(self, nome):
        pino, nivel = self.cfg.SINAIS[nome]
        return self.ler(pino) == nivel

    def ler_sinais(self):
        """uma leitura dos 4 pinos; devolve a lista de sinais que mudaram de estado aceito nesta volta"""
        mudou = []
        for n in self.cfg.SINAIS:
            v = self._alarme(n)
            c, k = self.candidato[n]
            k = k + 1 if v == c else 1
            self.candidato[n] = (v, k)
            if k >= self.cfg.FIRME and v != self.estado[n]:
                self.estado[n] = v
                self.seq += 1
                self.fila.append({"sinal": n, "ativo": v, "seq": self.seq})
                mudou.append(n)
        return mudou

    def algum_ativo(self):
        return any(a["ativo"] for a in self.fila)

    def ler_bateria(self):
        if self.bateria is None:
            return
        if self.ult_bateria is not None and self.desde(self.ult_bateria) < self.cfg.BATERIA_MS:
            return
        self.ult_bateria = self.agora()
        try:
            d = self.bateria()
        except Exception:
            d = None
        if d:
            self.leitura = d                # a mais nova substitui a que não foi entregue

    def _enviar_tela(self):
        if self.leitura is None:
            return self.para_tela(list(self.fila))
        if self.para_tela(list(self.fila), self.leitura):
            self.leitura = None
            return True
        return False

    def passo(self):
        """chamar a cada LEITURA_MS"""
        if self.ler_sinais():
            self.ult_envio = None           # aviso novo sai na hora, mesmo que a bateria tenha acabado de ir
        self.ler_bateria()
        if self.rede_atual == "casa":
            if self.fila and self.para_nuvem(list(self.fila)):
                self.fila = []
            if not self.fila and self.desde(self.na_casa) >= self.cfg.VOLTA_LAB_MS:
                self.rede("lab"); self.rede_atual = "lab"; self.ult_tela = self.agora()
            return
        if (self.fila or self.leitura is not None) and (self.ult_envio is None or self.desde(self.ult_envio) >= self.cfg.REENVIO_MS):
            self.ult_envio = self.agora()   # só a bateria também espera REENVIO_MS: tela fora não vira conexão a cada volta
            if self._enviar_tela() and self.fila:
                self.fila = []; self.ult_tela = self.agora()
        if not self.fila:
            self.ult_tela = self.agora()
        elif self.algum_ativo() and self.desde(self.ult_tela) >= self.cfg.TELA_CALADA_MS:
            self.rede("casa"); self.rede_atual = "casa"; self.na_casa = self.agora()
            if self.para_nuvem(list(self.fila)):
                self.fila = []
