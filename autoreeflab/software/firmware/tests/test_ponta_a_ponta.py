"""Ponta a ponta: o Edge (software/edge) fala por TCP com o firmware rodando no PC com a HAL falsa (pc.py, outro
processo), pelo TransporteWiFi de verdade. Relógio real: cada teste leva alguns segundos."""
import json
import os
import socket
import subprocess
import sys
import time

import pytest
import utime

from edge import contrato
from edge.banco import Banco
from edge.executor import Executor
from edge.relogio import Relogio
from edge.transporte import TransporteWiFi

PC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pc.py")

KH_CURTO = {
    "protocolo": "kh-curto", "versao": 1, "contrato": "1.1", "precisa": {"torre": ">=1.1"},
    "reagentes": ["KH TIT"], "calibracoes": [],
    "etapas": [
        {"id": "enxague", "tipo": "lavar", "em": "torre", "celula": "t", "ciclos": 1, "retomavel": True},
        {"id": "purga", "tipo": "purgar", "em": "torre", "celula": "t", "canal": 1, "vezes": 1, "retomavel": True},
        {"id": "amostra", "tipo": "dosar", "em": "torre", "celula": "t", "canal": 1, "fonte": "amostra", "massa_g": 2.0,
         "tolerancia_g": 0.1},
        {"id": "agitar", "tipo": "agitar", "em": "torre", "celula": "t", "rpm": 400},
        {"id": "descanso", "tipo": "aguardar", "s": 1, "retomavel": True},
        {"id": "titular", "tipo": "repetir", "ate": "fim_de_curva", "delta_mV": 150, "max_passos": 30, "passo": [
            {"tipo": "dosar", "em": "torre", "celula": "t", "canal": 6, "fonte": "KH TIT", "massa_g": 0.1},
            {"tipo": "aguardar_estavel", "em": "torre", "celula": "t", "canal": "ph", "deriva_mV_s": 2, "max_s": 5},
            {"tipo": "ler", "em": "torre", "celula": "t", "canais": ["ph", "temperatura", "massa"]}]},
        {"id": "descartar", "tipo": "esvaziar", "em": "torre", "celula": "t", "deixar_mL": 6, "retomavel": True}],
    "limites": {"duracao_max_min": 10}, "falhas": {"repetir_etapa": 0, "depois": "abortar_com_lavagem"},
}


def porta_livre():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Firmware:
    def __init__(self, porta, *extra):
        self.p = subprocess.Popen([sys.executable, PC, "--instrumento", "torre", "--porta", str(porta), "--rapido", *extra],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        linha = self.p.stdout.readline().split()
        assert linha[:1] == ["PORTA"], self.p.stderr.read()
        self.boot = linha[2]

    def matar(self):
        self.p.kill()
        self.p.wait(5)


@pytest.fixture
def ligar():
    utime.usar_real()
    vivos = []

    def _l(porta=None, *extra, vida_s=1.0):
        porta = porta or porta_livre()
        fw = Firmware(porta, *extra)
        tr = TransporteWiFi("torre", "127.0.0.1", porta, vida_s=vida_s)
        vivos.append((fw, tr))
        assert tr.conectado(5)
        return fw, tr, porta
    yield _l
    for fw, tr in vivos:
        tr.fechar()
        if fw.p.poll() is None:
            fw.matar()


def receber_ate(tr, pred, timeout=10.0):
    fim, vistas = time.monotonic() + timeout, []
    while time.monotonic() < fim:
        l = tr.receber(0.2)
        if l is None:
            continue
        m = contrato.ler_linha(l)          # schema + CRC do contrato, do lado do Edge
        vistas.append(m)
        if pred(m):
            return m, vistas
    raise AssertionError("não chegou; vistas: %s" % [v["tipo"] for v in vistas])


def cmd(tr, seq, cid, acao, args):
    tr.enviar(contrato.escrever_linha({"v": contrato.VERSAO, "dev": "torre", "seq": seq, "tipo": "cmd", "id": cid,
                                       "acao": acao, "args": args}))
    return receber_ate(tr, lambda m: m.get("id") == cid and m["tipo"] in ("ack", "err"))


def test_edge_e_firmware_dosar_ler_estado_e_reenvio(ligar):
    fw, tr, _ = ligar()
    _, vistas = receber_ate(tr, lambda m: m.get("evento") == "reinicio")
    assert [m["tipo"] for m in vistas] == ["ola", "cap", "evt"] and vistas[0]["contrato"] == "1.1"
    est, _ = cmd(tr, 1, "c-e2e-0001", "estado", {})
    assert est["res"]["boot"] == fw.boot and est["res"]["ultimos_ids"] == []
    ack, antes = cmd(tr, 2, "c-e2e-0002", "dosar", {"celula": "t", "canal": 1, "massa_g": 2.0})
    assert ack["ok"] and abs(ack["res"]["massa_g"] - 2.0) <= 0.1
    assert any(m.get("evento") == "dose_fim" for m in antes)
    tel_ack, vistas = cmd(tr, 3, "c-e2e-0003", "ler", {"celula": "t", "canais": ["ph", "massa"]})
    tel = next(m for m in vistas if m["tipo"] == "tel")
    assert abs(tel["dados"]["massa_g"] - ack["res"]["massa_g"]) < 0.01
    # o mesmo id de novo: mesma resposta, a massa não muda
    ack2, _ = cmd(tr, 4, "c-e2e-0002", "dosar", {"celula": "t", "canal": 1, "massa_g": 2.0})
    assert ack2["res"] == ack["res"]
    _, vistas = cmd(tr, 5, "c-e2e-0005", "ler", {"celula": "t", "canais": ["massa"]})
    assert abs(next(m for m in vistas if m["tipo"] == "tel")["dados"]["massa_g"] - ack["res"]["massa_g"]) < 0.01
    est, _ = cmd(tr, 6, "c-e2e-0006", "estado", {})
    assert est["res"]["ultimos_ids"] == ["c-e2e-0002", "c-e2e-0003", "c-e2e-0005"]


def test_kh_curto_do_edge_no_firmware(ligar, tmp_path):
    fw, tr, _ = ligar()
    rel = Relogio()
    db = Banco(str(tmp_path / "edge.db"), "central-1", rel)
    try:
        ex = Executor(db, {"torre": tr}, rel)
        eid = ex.criar(KH_CURTO)
        assert ex.rodar(eid) == "concluida"
        evs = db.eventos()
        for i in range(0, len(evs), 500):
            contrato.validar("evento", {"edge": "central-1", "eventos": evs[i:i + 500]})
        doses = [e for e in evs if e["tipo"] == "dose"]
        tit = [d for d in doses if d["corpo"]["canal"] == 6]
        assert 2 <= len(tit) <= 12 and all(abs(d["corpo"]["massa_g"] - 0.1) <= 0.006 for d in tit)
        lidas = [e["corpo"]["dados"]["ph_mV"] for e in evs if e["tipo"] == "leitura" and e["corpo"].get("etapa") == "titular.2"]
        assert lidas[-1] - lidas[0] >= 150                  # a curva desceu até o fim (delta_mV do protocolo)
        assert not [e for e in evs if e["tipo"] == "erro"]
        assert db.con.execute("SELECT boot FROM dispositivos WHERE id='torre'").fetchone()[0] == fw.boot
    finally:
        db.fechar()


def test_firmware_reinicia_boot_novo_e_o_edge_reconecta(ligar):
    fw, tr, porta = ligar()
    est, _ = cmd(tr, 1, "c-e2e-0101", "estado", {})
    fw.matar()
    fw2 = Firmware(porta)                                    # mesmo instrumento, firmware reiniciado
    try:
        time.sleep(0.3)
        assert tr.conectado(15)
        est2, _ = cmd(tr, 2, "c-e2e-0102", "estado", {})
        assert est2["res"]["boot"] == fw2.boot != est["res"]["boot"] and tr.conexoes >= 2
    finally:
        fw2.matar()


def test_sem_vida_do_edge_o_firmware_fica_seguro(ligar):
    fw, tr, _ = ligar(None, "--vida-ms", "1500", vida_s=60)  # o Edge "travou": não manda mais vida
    ack, _ = cmd(tr, 1, "c-e2e-0201", "agitar", {"celula": "t", "rpm": 400})
    evt, _ = receber_ate(tr, lambda m: m.get("evento") == "estado_seguro", timeout=5)
    assert evt["dados"]["motivo"] == "vida"
    est, _ = cmd(tr, 2, "c-e2e-0202", "estado", {})
    assert est["res"]["seguro"] is False                    # a mensagem do Edge conta como vida de novo
