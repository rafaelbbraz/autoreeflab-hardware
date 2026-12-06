"""Testes do firmware no PC: CPython + shims (utime, machine, network) + HAL falsa. Cada mensagem que o firmware
manda é conferida no schema do contrato e no CRC pelo próprio contrato/validar.py."""
import json
import os
import sys

import pytest

AQUI = os.path.dirname(os.path.abspath(__file__))
FIRMWARE = os.path.dirname(AQUI)
SOFTWARE = os.path.dirname(FIRMWARE)
sys.path[:0] = [os.path.join(FIRMWARE, "shims"), FIRMWARE, os.path.join(SOFTWARE, "contrato"), os.path.join(SOFTWARE, "edge")]

import utime  # noqa: E402
import validar  # noqa: E402  (contrato/validar.py, importável desde o 1.1)
from arl import inicio  # noqa: E402
from arl.hal_falsa import HalFalsa  # noqa: E402
from arl.transporte import Memoria  # noqa: E402


def conferir(linha):
    """linha do firmware → dict; falha o teste se não passar no contrato (schema + CRC)"""
    m = json.loads(linha)
    e = validar.erros("mensagem", m)
    assert not e, (e, linha)
    return m


class Central:
    """faz o papel da central (Edge) no transporte em memória"""

    def __init__(self, nucleo, tr, dev):
        self.n, self.tr, self.dev = nucleo, tr, dev
        self.seq, self.ncmd = 0, 0
        self._ms_vida = 0

    def linha(self, tipo, v=None, **campos):
        self.seq += 1
        m = validar.assinar({"v": v or validar.VERSAO, "dev": self.dev, "seq": self.seq, "tipo": tipo, **campos})
        return json.dumps(m, separators=(",", ":"), ensure_ascii=False)

    def novo_id(self):
        self.ncmd += 1
        return "c-teste-%04d" % self.ncmd

    def entrar_cmd(self, acao, args=None, cid=None):
        cid = cid or self.novo_id()
        corpo = {"id": cid, "acao": acao}
        if args is not None:
            corpo["args"] = args
        self.tr.entrar(self.linha("cmd", **corpo))
        return cid

    def cmd(self, acao, args=None, cid=None):
        """manda um comando, roda o firmware até responder; devolve as mensagens novas (já conferidas)"""
        n0 = len(self.tr.saidas)
        self.entrar_cmd(acao, args, cid)
        self.n.passo()
        return [conferir(x) for x in self.tr.saidas[n0:]]

    def saidas(self, desde=0):
        return [conferir(x) for x in self.tr.saidas[desde:]]

    def vida_automatica(self, periodo_ms=1000):
        """manda `vida` a cada periodo_ms do relógio falso (como o Edge a cada 1 s)"""
        def gancho():
            self._ms_vida += 1
            if self._ms_vida >= periodo_ms:
                self._ms_vida = 0
                self.tr.entrar(self.linha("vida", t_ms=0))
        utime.ao_avancar(gancho)

    def no_ms(self, ms, f):
        """roda f() uma vez, quando o relógio falso tiver andado ms a partir de agora"""
        estado = {"n": 0, "feito": False}

        def gancho():
            estado["n"] += 1
            if not estado["feito"] and estado["n"] >= ms:
                estado["feito"] = True
                f()
        utime.ao_avancar(gancho)


@pytest.fixture(autouse=True)
def relogio_falso():
    utime.usar_falso()
    yield
    utime.usar_real()


@pytest.fixture
def montar():
    """montar('torre', **troca_de_config) → (nucleo, hal, central). Já conectado (ola/cap/reinicio na saída)."""
    def _m(instrumento="torre", vazao=None, conectar=True, **cfg):
        c = inicio.config(instrumento)
        for k, v in cfg.items():
            setattr(c, k, v)
        hal = HalFalsa(c, vazao=vazao)
        tr = Memoria()
        n = inicio.montar(c, hal, tr)
        central = Central(n, tr, c.DEV)
        if conectar:
            tr.conectar()
            n.passo()
        return n, hal, central
    return _m


def ack_de(msgs):
    return next(m for m in msgs if m["tipo"] in ("ack", "err"))
