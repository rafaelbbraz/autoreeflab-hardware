"""Cada intertravamento do firmware, com o relógio falso (determinístico). Valem sem a central."""
import machine
import utime
import pytest

from arl.seguranca import Intertravamento
from conftest import ack_de


# ------------------------------------------------------------------ vigia de hardware
def test_watchdog_ligado_e_alimentado_durante_acao_longa(montar):
    n, hal, c = montar()
    c.vida_automatica()
    assert hal.wdt.timeout == 8000
    c.cmd("lavar", {"celula": "t", "ciclos": 2})
    assert hal.wdt.alimentacoes > 100 and hal.wdt.maior_intervalo <= 2 * n.cfg.PERIODO_MS


def test_watchdog_reinicia_se_o_laco_travar(montar):
    n, hal, c = montar()
    n.passo()
    utime.avancar(n.cfg.WDT_MS + 1)          # o laço travou (I2C preso, laço infinito…): ninguém alimenta
    assert hal.wdt.expirou()                 # no Pico, o RP2040 reinicia; as saídas nascem em 0 (pull-down, doc 04)


# ------------------------------------------------------------------ tempo máximo por bomba
def test_bomba_travada_para_no_tempo_maximo(montar):
    n, hal, c = montar(vazao={"reagente": 0.0})
    c.vida_automatica()
    t0 = utime.ticks_ms()
    e = ack_de(c.cmd("dosar", {"celula": "t", "canal": 6, "massa_g": 0.02}))
    dt = utime.ticks_diff(utime.ticks_ms(), t0)
    teto = (3.0 * 0.02 / 0.012 + 10) * 1000               # FATOR_TEMPO × previsto + folga = 15 s
    assert e["codigo"] == "intertravamento" and "tempo_bomba" in e["msg"]
    assert teto <= dt <= teto + 100 and not hal.ligados()


def test_teto_por_tipo_vale_mesmo_sem_dose(montar):
    n, hal, c = montar(TEMPO_MAX_S={"amostra": 1, "ro": 1, "descarte": 1, "hcl": 1, "tris": 1, "reagente": 1})
    n.seg.ligar_bomba(14)
    utime.avancar(1001)
    with pytest.raises(Intertravamento) as e:
        n.seg.verificar()
    assert e.value.motivo == "tempo_bomba" and not hal.bombas


# ------------------------------------------------------------------ dose limitada pela balança
def test_dose_disparada_e_cortada_pela_balanca(montar):
    n, hal, c = montar(vazao={"reagente": 2.0})            # 40× a vazão: passaria do alvo entre duas leituras
    e = ack_de(c.cmd("dosar", {"celula": "t", "canal": 6, "massa_g": 0.02}))
    assert e["tipo"] == "err" and e["codigo"] in ("intertravamento", "limite")
    assert hal.massa_g("t") <= 0.02 + 0.005 + 2.0 * n.cfg.PERIODO_MS / 1000 + 0.002   # no máximo 1 passo além do teto
    assert not hal.bombas


def test_celula_cheia_recusa_a_dose(montar):
    n, hal, c = montar(MASSA_MAX_G=10.0)
    e = ack_de(c.cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 12.0}))
    assert e["codigo"] == "limite" and hal.historico == []


# ------------------------------------------------------------------ vazamento
def test_vazamento_no_meio_da_dose(montar):
    n, hal, c = montar()
    c.vida_automatica()
    k = len(c.tr.saidas)
    c.no_ms(500, lambda: setattr(hal, "vazando", True))
    c.entrar_cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 8.2})
    n.passo()
    msgs = c.saidas(k)
    evs = [m.get("evento") for m in msgs if m["tipo"] == "evt"]
    assert evs[:2] == ["vazamento", "estado_seguro"]
    assert msgs[-1]["tipo"] == "err" and msgs[-1]["codigo"] == "intertravamento" and "vazamento" in msgs[-1]["msg"]
    assert not hal.ligados() and hal.massa_g("t") < 4
    # com o laço aberto, nada liga
    assert ack_de(c.cmd("agitar", {"celula": "t", "rpm": 300}))["codigo"] == "intertravamento"
    assert ack_de(c.cmd("estado", {}))["res"]["seguro"] is True
    # laço fechou: avisa e volta a aceitar (a central decide o que fazer)
    hal.vazando = False
    k = len(c.tr.saidas)
    n.passo()
    assert c.saidas(k)[0]["dados"] == {"laco": "fechado"}
    assert ack_de(c.cmd("agitar", {"celula": "t", "rpm": 300}))["tipo"] == "ack"


def test_vazamento_parado_desliga_o_agitador(montar):
    n, hal, c = montar()
    c.cmd("agitar", {"celula": "t", "rpm": 300})
    assert hal.ligados()
    hal.vazando = True
    n.passo()
    assert not hal.ligados()


# ------------------------------------------------------------------ sinal de vida da central
def test_sem_vida_por_5_s_vai_ao_estado_seguro_e_nao_retoma(montar):
    n, hal, c = montar()
    c.cmd("agitar", {"celula": "t", "rpm": 300})          # agitador fica ligado
    for _ in range(240):                                    # 4,8 s: ainda não
        n.passo()
        utime.sleep_ms(20)
    assert hal.ligados()
    k = len(c.tr.saidas)
    for _ in range(20):
        n.passo()
        utime.sleep_ms(20)
    (evt,) = c.saidas(k)
    assert evt["evento"] == "estado_seguro" and evt["dados"]["motivo"] == "vida" and not hal.ligados()
    assert ack_de(c.cmd("estado", {}))["res"]["seguro"] is False   # a central voltou (o estado é uma mensagem dela)
    assert not hal.ligados()                                # mas nada foi religado sozinho
    assert ack_de(c.cmd("agitar", {"celula": "t", "rpm": 300}))["tipo"] == "ack"


def test_sem_vida_no_meio_da_acao_para_tudo(montar):
    n, hal, c = montar()                                    # sem vida automática: a central "morreu" após mandar
    e = ack_de(c.cmd("lavar", {"celula": "t", "ciclos": 3}))
    assert e["codigo"] == "intertravamento" and "vida" in e["msg"] and not hal.ligados()


def test_sem_central_nunca_conectada_nao_dispara(montar):
    n, hal, c = montar(conectar=False)
    for _ in range(400):
        n.passo()
        utime.sleep_ms(20)
    assert c.tr.saidas == []                                # nada ligado, nada a avisar


# ------------------------------------------------------------------ uma bomba por célula
def test_nunca_duas_bombas_na_mesma_celula(montar):
    n, hal, c = montar()
    n.seg.ligar_bomba(1)
    with pytest.raises(Intertravamento) as e:
        n.seg.ligar_bomba(3)
    assert e.value.motivo == "celula_ocupada"
    n.seg.ligar_bomba(13)                                   # outra célula pode
    assert set(hal.bombas) == {1, 13}
    n.seg.desligar_tudo()


def test_sessao_inteira_nunca_liga_duas_na_mesma_celula(montar):
    n, hal, c = montar()
    c.vida_automatica()
    for acao, args in [("lavar", {"celula": "t", "ciclos": 2, "acido": True}), ("purgar", {"celula": "t", "vezes": 2}),
                       ("dosar", {"celula": "t", "canal": 1, "massa_g": 8.2}), ("esvaziar", {"celula": "t"}),
                       ("lavar", {"celula": "c", "ciclos": 1}), ("dosar", {"celula": "c", "canal": 16, "massa_g": 0.15})]:
        assert ack_de(c.cmd(acao, args))["tipo"] == "ack", acao
    assert hal.max_por_celula == {"t": 1, "c": 1}


# ------------------------------------------------------------------ encaixe e sensor
def test_fora_do_encaixe_nao_dosa_nem_pesa(montar):
    n, hal, c = montar()
    hal.fora_do_encaixe = True
    assert ack_de(c.cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 1.0}))["codigo"] == "intertravamento"
    assert ack_de(c.cmd("ler", {"celula": "t", "canais": ["massa"]}))["codigo"] == "intertravamento"
    assert hal.historico == []


def test_sensor_que_falha_vira_err_sensor_e_desliga(montar):
    n, hal, c = montar()
    c.cmd("agitar", {"celula": "t", "rpm": 300})
    hal.falha_sensor = "balanca"
    e = ack_de(c.cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 1.0}))
    assert e["codigo"] == "sensor" and not hal.ligados()
