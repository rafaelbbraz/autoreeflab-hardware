# nucleo.py — o núcleo comum dos instrumentos: protocolo do contrato 1.1 linha a linha, memória de ids, vigias.
#
# Uma linha JSON por mensagem. Recebe da central: `cmd` e `vida`. Manda: `ola` e `cap` ao conectar (e `evt reinicio`
# na 1ª conexão depois de ligar), `tel`/`evt`/`ack` ou `err` de cada comando, e `evt` dos vigias.
#
# Regras (contrato/README.md):
#  - CRC-32 do JSON canônico sem o `crc` (jsonc.py); linha com CRC errado → `err crc` SEM id (a central reenvia);
#  - um comando por vez. Chegou outro durante uma ação: `err ocupado` (com o id); `estado` responde na hora; `parar`
#    para a ação em curso;
#  - memória dos últimos 16 ids com a resposta inteira (tel/evt/ack ou err). O mesmo id de novo devolve a mesma resposta
#    sem repetir a ação. `estado` e os erros de linha (crc, formato, ocupado, ação desconhecida) não entram;
#  - `boot` novo a cada reinício: a central sabe que a memória de ids se perdeu;
#  - toda mensagem válida da central é sinal de vida; sem nada por VIDA_MAX_MS → estado seguro (`evt estado_seguro`).
#    Ao voltar, o firmware não retoma nada sozinho: a central decide.
import arl
from arl import jsonc, tempo
from arl.seguranca import Seguranca, Intertravamento, ErroCmd
from arl.hal import NaoTem

MEMORIA_IDS = 16
CONECTOU, LINHA, GRANDE = "conectou", "linha", "grande"
_ID_OK = "abcdefghijklmnopqrstuvwxyz0123456789-"
CAUSAS = {"vida": "estado_seguro", "vazamento": "vazamento"}


def id_valido(cid):
    if not isinstance(cid, str) or not cid.startswith("c-") or not 6 <= len(cid) <= 62:
        return False
    for ch in cid[2:]:
        if ch not in _ID_OK:
            return False
    return True


def r4(x):
    return round(x, 4)


class Nucleo:
    def __init__(self, cfg, hal, transporte, acoes_cls):
        self.cfg, self.hal, self.tr = cfg, hal, transporte
        self.seg = Seguranca(cfg, hal)
        self.uptime = tempo.Uptime()
        hal.iniciar()
        hal.watchdog_iniciar(cfg.WDT_MS)
        self.boot = "boot-" + jsonc.hex8(hal.aleatorio32() & 0xFFFFFFFF)
        self.causa = hal.causa_reinicio()
        self.seq = 0
        self.memoria = []           # [[id, [(tipo, campos), …]], …] do mais antigo ao mais novo
        self.ocupado = None         # id do comando em execução
        self.parar_pedido = False
        self.respostas = None       # respostas do comando em curso (tel/evt antes do ack)
        self.vida_t = None          # ticks da última mensagem válida da central (None = nunca)
        self.reinicio_avisado = False
        self.vazamento_antes = False
        self.acoes = acoes_cls(self)

    # ================================================================== saída
    def enviar(self, tipo, campos):
        self.seq = (self.seq + 1) & 0xFFFFFFFF
        m = {"v": arl.CONTRATO, "dev": self.cfg.DEV, "seq": self.seq, "tipo": tipo}
        for k in campos:
            m[k] = campos[k]
        self.tr.enviar(jsonc.assinar(m))

    def emitir(self, tipo, campos):
        """tel/evt de dentro de uma ação: vai junto da resposta do comando (e fica na memória do id)"""
        if self.respostas is not None:
            self.respostas.append((tipo, campos))
        else:
            self.enviar(tipo, campos)

    def t_ms(self):
        return self.uptime()

    def _err(self, cid, codigo, msg):
        c = {"codigo": codigo, "msg": str(msg)[:200]}
        if cid is not None:
            c["id"] = cid
        self.enviar("err", c)

    # ================================================================== laço
    def rodar(self):
        while True:
            self.passo()
            tempo.dormir(self.cfg.PERIODO_MS)

    def passo(self):
        """uma volta do laço parado: atende a rede e vigia"""
        try:
            self._servir()
            self._vigiar()
        except Intertravamento:
            pass            # parado não há comando para responder; os vigias já mandaram o evt

    def esperar(self, ms):
        """espera DENTRO de uma ação, sem parar de vigiar nem de atender a rede. Levanta Intertravamento."""
        t0 = tempo.agora()
        while True:
            self._servir()
            self._vigiar()
            if self.parar_pedido:
                raise Intertravamento("parar", "parado pela central")
            r = ms - tempo.desde(t0)
            if r <= 0:
                return
            tempo.dormir(r if r < self.cfg.PERIODO_MS else self.cfg.PERIODO_MS)

    def _servir(self):
        self.hal.watchdog_alimentar()
        self.uptime()
        while True:
            ev = self.tr.proximo()
            if ev is None:
                return
            if ev[0] == CONECTOU:
                self._conectou()
            elif ev[0] == GRANDE:
                self._err(None, "formato", "linha grande demais")
            else:
                self._linha(ev[1])

    def _vigiar(self):
        vaz = self.hal.vazamento()
        if vaz != self.vazamento_antes:
            self.vazamento_antes = vaz
            if vaz:
                self.seg.desligar_tudo()
            self.enviar("evt", {"t_ms": self.t_ms(), "evento": "vazamento", "dados": {"laco": "aberto" if vaz else "fechado"}})
            if vaz:
                self.enviar("evt", {"t_ms": self.t_ms(), "evento": "estado_seguro", "dados": {"motivo": "vazamento"}})
        if vaz and self.ocupado is not None:
            raise Intertravamento("vazamento", "laço de vazamento aberto")
        if (self.vida_t is not None and self.seg.seguro is None
                and tempo.desde(self.vida_t) > self.cfg.VIDA_MAX_MS):
            self.seg.entrar_seguro("vida")
            self.enviar("evt", {"t_ms": self.t_ms(), "evento": "estado_seguro",
                                "dados": {"motivo": "vida", "sem_sinal_ms": tempo.desde(self.vida_t)}})
            if self.ocupado is not None:
                raise Intertravamento("vida", "sem sinal de vida da central")
        self.seg.verificar()

    # ================================================================== entrada
    def _conectou(self):
        self.seq = 0                       # o seq é por conexão (contrato)
        self.vida_t = tempo.agora()        # a central conectou: o relógio de vida começa
        cfg = self.cfg
        self.enviar("ola", {"modelo": cfg.MODELO, "serie": self.hal.serie(), "firmware": arl.FIRMWARE,
                            "contrato": arl.CONTRATO})
        self.enviar("cap", self.capacidades())
        if not self.reinicio_avisado:
            self.reinicio_avisado = True
            self.enviar("evt", {"t_ms": self.t_ms(), "evento": "reinicio", "dados": {"boot": self.boot, "causa": self.causa}})

    def capacidades(self):
        cfg = self.cfg
        acoes = [a for a in cfg.ACOES if a != "girar" or self.hal.tem_giro]
        nomes = {"ph": "ph_mV", "temperatura": "temperatura_C", "massa": "massa_g", "ec": "ec_mS", "orp": "orp_mV"}
        leit = []
        for c in cfg.LEITURAS:
            if c == "as7341":
                leit += ["as7341_" + f for f in ("f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "clear", "nir")]
            elif c in getattr(cfg, "METODOS", {}):
                leit += [c + s for s in ("_V", "_escuro_V", "_sinal_V")]
            else:
                leit.append(nomes.get(c, c))
        cap = {"acoes": acoes, "canais_leitura": leit,
               "limites": {"vida_max_s": cfg.VIDA_MAX_MS / 1000, "memoria_ids": MEMORIA_IDS,
                           "bombas_por_celula": cfg.BOMBAS_POR_CELULA}}
        if cfg.CELULAS:
            cap["celulas"] = list(cfg.CELULAS)
        if cfg.CANAIS:
            cap["canais"] = sorted(cfg.CANAIS)
        for nome, attr in (("massa_max_g", "MASSA_MAX_G"), ("gavetas", "N_GAVETAS"), ("volume_max_uL", "VOLUME_MAX_UL")):
            if hasattr(cfg, attr):
                cap["limites"][nome] = getattr(cfg, attr)
        return cap

    def _linha(self, linha):
        try:
            m, can = jsonc.ler(linha)
        except jsonc.ErroJSON as e:
            return self._err(None, "formato", "JSON: %s" % e)
        if not isinstance(m, dict):
            return self._err(None, "formato", "a mensagem não é um objeto")
        if m.get("crc") != jsonc.crc_texto(can):
            return self._err(None, "crc", "crc não confere")
        if m.get("v") not in arl.CONTRATOS_ACEITOS:
            return self._err(None, "formato", "versão do contrato %s" % m.get("v"))
        if m.get("dev") != self.cfg.DEV:
            return self._err(None, "formato", "mensagem para %s, aqui é %s" % (m.get("dev"), self.cfg.DEV))
        tipo = m.get("tipo")
        if tipo not in ("cmd", "vida"):
            return self._err(None, "formato", "tipo %s não vem da central" % tipo)
        # mensagem válida da central = sinal de vida. Se estava seguro por falta dela, sai do seguro (sem retomar nada)
        self.vida_t = tempo.agora()
        if self.seg.seguro == "vida":
            self.seg.sair_seguro()
        if tipo == "cmd":
            self._cmd(m)

    # ================================================================== comandos
    def _lembrar(self, cid, resp):
        self.memoria.append([cid, resp])
        while len(self.memoria) > MEMORIA_IDS:
            self.memoria.pop(0)

    def _lembrado(self, cid):
        for i, r in self.memoria:
            if i == cid:
                return r
        return None

    def ultimos_ids(self):
        return [i for i, _ in self.memoria]

    def estado(self):
        return {"boot": self.boot, "firmware": arl.FIRMWARE, "contrato": arl.CONTRATO, "ultimos_ids": self.ultimos_ids(),
                "ocupado": self.ocupado is not None, "seguro": self.seg.seguro is not None or self.vazamento_antes}

    def _cmd(self, m):
        cid, acao, args = m.get("id"), m.get("acao"), m.get("args", {})
        if not id_valido(cid):
            return self._err(None, "formato", "id do comando fora do padrão")
        if not isinstance(args, dict):
            return self._err(cid, "formato", "args não é objeto")
        if acao == "estado":                         # consulta: não entra na memória, responde mesmo ocupado
            return self.enviar("ack", {"id": cid, "ok": True, "t_ms": 0, "acao": "estado", "res": self.estado()})
        lembrado = self._lembrado(cid)
        if lembrado is not None:                     # mesmo id: repete a resposta, NÃO repete a ação
            for tipo, campos in lembrado:
                self.enviar(tipo, campos)
            return
        if self.ocupado is not None:
            if acao == "parar":
                self.parar_pedido = True
                self._lembrar(cid, [("ack", {"id": cid, "ok": True, "t_ms": 0, "acao": "parar", "res": {"parou": self.ocupado}})])
                return self.enviar("ack", {"id": cid, "ok": True, "t_ms": 0, "acao": "parar", "res": {"parou": self.ocupado}})
            return self._err(cid, "ocupado", "executando %s" % self.ocupado)
        if acao not in self.cfg.ACOES or (acao == "girar" and not self.hal.tem_giro):
            return self._err(cid, "acao_desconhecida", "%s não existe em %s" % (acao, self.cfg.DEV))
        self._executar(cid, acao, args)

    def _executar(self, cid, acao, args):
        self.ocupado, self.parar_pedido, self.respostas = cid, False, []
        t0 = tempo.agora()
        try:
            r = getattr(self.acoes, acao)(args)
            res, cel = r if isinstance(r, tuple) else (r, None)
            ack = {"id": cid, "ok": True, "t_ms": tempo.desde(t0), "acao": acao, "res": res or {}}
            if cel is not None:
                ack["celula"] = cel
            self.respostas.append(("ack", ack))
        except Intertravamento as e:
            self.seg.desligar_tudo()
            self.respostas.append(("err", {"id": cid, "codigo": "intertravamento", "msg": ("%s: %s" % (e.motivo, e.msg))[:200]}))
        except ErroCmd as e:
            self.seg.desligar_tudo()
            self.respostas.append(("err", {"id": cid, "codigo": e.codigo, "msg": e.msg[:200]}))
        except NaoTem as e:
            self.seg.desligar_tudo()
            self.respostas.append(("err", {"id": cid, "codigo": "acao_desconhecida", "msg": ("sem %s" % e)[:200]}))
        except OSError as e:
            self.seg.desligar_tudo()
            self.respostas.append(("err", {"id": cid, "codigo": "sensor", "msg": ("%s" % e)[:200]}))
        except Exception as e:  # erro de programa: seguro primeiro
            self.seg.desligar_tudo()
            self.respostas.append(("err", {"id": cid, "codigo": "interno", "msg": ("%s: %s" % (type(e).__name__, e))[:200]}))
        resp, self.respostas = self.respostas, None
        self.ocupado, self.parar_pedido = None, False
        self._lembrar(cid, resp)
        for tipo, campos in resp:
            self.enviar(tipo, campos)
