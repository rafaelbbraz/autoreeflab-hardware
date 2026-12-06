"""Reenvio idempotente: o mesmo id devolve a mesma resposta sem repetir a ação; memória dos últimos 16 ids."""
from conftest import ack_de


def _sem_envelope(msgs):
    return [{k: v for k, v in m.items() if k not in ("seq", "crc")} for m in msgs]


def test_mesmo_id_devolve_a_mesma_resposta_e_nao_doseia_de_novo(montar):
    n, hal, c = montar()
    a = c.cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 8.2}, cid="c-0193a1c2-81")
    massa, h = hal.massa_g("t"), len(hal.historico)
    b = c.cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 8.2}, cid="c-0193a1c2-81")
    assert _sem_envelope(a) == _sem_envelope(b)                  # mesma resposta (dose_fim + ack)
    assert [m["seq"] for m in b] != [m["seq"] for m in a]        # mas com seq e crc novos
    assert len(hal.historico) == h and abs(hal.massa_g("t") - massa) < 0.002


def test_reenvio_depois_de_reconectar(montar):
    n, hal, c = montar()
    a = c.cmd("ler", {"celula": "t", "canais": ["massa"]}, cid="c-teste-rc")
    c.tr.conectar()                                              # a central caiu e voltou
    n.passo()
    b = c.cmd("ler", {"celula": "t", "canais": ["massa"]}, cid="c-teste-rc")
    assert _sem_envelope(a) == _sem_envelope(b)


def test_memoria_guarda_os_ultimos_16(montar):
    n, hal, c = montar()
    ids = ["c-teste-m%02d" % i for i in range(20)]
    for i in ids:
        c.cmd("agitar", {"celula": "c", "rpm": 100}, cid=i)
    est = ack_de(c.cmd("estado", {}))["res"]
    assert est["ultimos_ids"] == ids[-16:]                       # do mais antigo ao mais novo
    # o 1º já saiu da memória: reenviar executa de novo (a central só reenvia ids pendentes, que estão sempre lá)
    h = len(n.memoria)
    c.cmd("agitar", {"celula": "c", "rpm": 100}, cid=ids[0])
    assert ack_de(c.cmd("estado", {}))["res"]["ultimos_ids"][-1] == ids[0] and len(n.memoria) == h


def test_erro_depois_de_mexer_tambem_fica_guardado(montar):
    n, hal, c = montar(vazao={"reagente": 0.0})                  # mini travada: a dose para no tempo máximo
    c.vida_automatica()
    a = ack_de(c.cmd("dosar", {"celula": "t", "canal": 6, "massa_g": 0.02}, cid="c-teste-trav"))
    assert a["codigo"] == "intertravamento"
    h = len(hal.historico)
    b = ack_de(c.cmd("dosar", {"celula": "t", "canal": 6, "massa_g": 0.02}, cid="c-teste-trav"))
    assert _sem_envelope([a]) == _sem_envelope([b]) and len(hal.historico) == h


def test_reiniciar_perde_a_memoria_e_troca_o_boot(montar):
    n1, hal, c = montar()
    c.cmd("agitar", {"celula": "t", "rpm": 100}, cid="c-teste-r1")
    from arl import inicio
    from arl.transporte import Memoria
    tr = Memoria()
    n2 = inicio.montar(n1.cfg, hal, tr)                         # mesmo hardware, firmware reiniciado
    assert n2.boot != n1.boot and n2.memoria == [] and not hal.ligados()   # nasce desligado
