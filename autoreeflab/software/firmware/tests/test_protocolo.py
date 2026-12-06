"""Protocolo do contrato 1.1 no firmware: ola/cap/evt ao conectar, cmd/ack/tel/evt/err, estado, ocupado, parar."""
import validar
from conftest import ack_de, conferir


def test_ao_conectar_manda_ola_cap_e_reinicio(montar):
    n, hal, c = montar("torre")
    ola, cap, rein = c.saidas()
    assert [ola["tipo"], cap["tipo"], rein["tipo"]] == ["ola", "cap", "evt"]
    assert ola["contrato"] == "1.1" and ola["firmware"] == "0.1.0" and ola["seq"] == 1
    assert cap["celulas"] == ["t", "c"] and cap["canais"] == list(range(1, 30))
    assert {"dosar", "estado", "parar", "ler"} <= set(cap["acoes"]) and cap["limites"]["bombas_por_celula"] == 1
    assert rein["evento"] == "reinicio" and rein["dados"]["boot"] == n.boot
    # reconectar: seq recomeça, sem outro `reinicio`
    k = len(c.tr.saidas)
    c.tr.conectar()
    n.passo()
    novas = c.saidas(k)
    assert [m["tipo"] for m in novas] == ["ola", "cap"] and novas[0]["seq"] == 1


def test_cap_de_cada_instrumento_passa_no_contrato(montar):
    for inst in ("torre", "sondas", "fluorimetro"):
        _, _, c = montar(inst)
        assert all(m["dev"] == inst for m in c.saidas())


def test_estado_devolve_o_formato_do_contrato_1_1(montar):
    n, _, c = montar()
    c.cmd("agitar", {"celula": "t", "rpm": 300}, cid="c-teste-agita")
    r = ack_de(c.cmd("estado", {}))
    assert r["tipo"] == "ack" and r["acao"] == "estado"
    assert set(r["res"]) == {"boot", "firmware", "contrato", "ultimos_ids", "ocupado", "seguro"}
    assert r["res"]["ultimos_ids"] == ["c-teste-agita"] and r["res"]["boot"] == n.boot
    assert validar.erros("mensagem", r) == []
    # estado não entra na memória
    assert ack_de(c.cmd("estado", {}))["res"]["ultimos_ids"] == ["c-teste-agita"]


def test_boot_novo_a_cada_reinicio(montar):
    boots = {montar()[0].boot for _ in range(20)}
    assert len(boots) == 20


def test_crc_errado_e_err_sem_id_e_nada_acontece(montar):
    n, hal, c = montar()
    linha = c.linha("cmd", id="c-teste-crc1", acao="dosar", args={"celula": "t", "canal": 6, "massa_g": 0.02})
    k = len(c.tr.saidas)
    c.tr.entrar(linha[:-3] + ("0" if linha[-3] != "0" else "1") + linha[-2:])   # troca o último hex do crc
    n.passo()
    (e,) = c.saidas(k)
    assert e["tipo"] == "err" and e["codigo"] == "crc" and "id" not in e
    assert hal.historico == [] and n.memoria == []


def test_linhas_fora_do_contrato(montar):
    n, hal, c = montar()
    casos = [("{nao json", "formato"), ('[1,2]', "formato"),
             (c.linha("vida", v="2.0", t_ms=1), "formato"),
             (c.linha("ack", id="c-teste-0001", ok=True), "formato")]
    for linha, cod in casos:
        k = len(c.tr.saidas)
        c.tr.entrar(linha)
        n.passo()
        (e,) = c.saidas(k)
        assert e["tipo"] == "err" and e["codigo"] == cod, linha
    # outro dev
    outro = validar.assinar({"v": "1.1", "dev": "sondas", "seq": 1, "tipo": "vida", "t_ms": 1})
    import json
    k = len(c.tr.saidas)
    c.tr.entrar(json.dumps(outro))
    n.passo()
    assert c.saidas(k)[0]["codigo"] == "formato"
    assert hal.historico == []


def test_contrato_1_0_continua_aceito(montar):
    n, _, c = montar()
    k = len(c.tr.saidas)
    c.tr.entrar(c.linha("cmd", v="1.0", id="c-teste-v10", acao="ler", args={"celula": "t", "canais": ["massa"]}))
    n.passo()
    assert [m["tipo"] for m in c.saidas(k)] == ["tel", "ack"]


def test_acao_desconhecida_e_args_ruins(montar):
    _, hal, c = montar()
    assert ack_de(c.cmd("valvula", {"n": 1, "aberta": True}))["codigo"] == "acao_desconhecida"
    assert ack_de(c.cmd("dosar", {"celula": "t", "canal": 16, "massa_g": 0.1}))["codigo"] == "formato"   # canal da c
    assert ack_de(c.cmd("dosar", {"celula": "t", "canal": 6}))["codigo"] == "formato"                     # sem massa
    assert ack_de(c.cmd("ler", {"celula": "c", "canais": ["ph"]}))["codigo"] == "formato"                 # pH só na t
    assert ack_de(c.cmd("ler", {"canais": ["massa"]}))["codigo"] == "formato"                             # sem célula
    assert ack_de(c.cmd("agitar", {"celula": "t", "rpm": 5000}))["codigo"] == "limite"
    assert hal.historico == []


def test_dosar_manda_dose_fim_e_ack_com_a_massa_da_balanca(montar):
    _, hal, c = montar()
    msgs = c.cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 8.2}, cid="c-teste-amostra")
    evt, ack = msgs
    assert evt["evento"] == "dose_fim" and evt["celula"] == "t" and evt["dados"]["canal"] == 1
    assert ack["ok"] and ack["celula"] == "t" and ack["acao"] == "dosar"
    assert abs(ack["res"]["massa_g"] - 8.2) <= max(0.005, 0.05 * 8.2)
    assert abs(hal.massa_g("t") - ack["res"]["massa_g"]) < 0.01
    assert not hal.bombas
    # titulante pequeno: 0,02 g ± 5 mg
    ack = ack_de(c.cmd("dosar", {"celula": "t", "canal": 6, "massa_g": 0.02}))
    assert ack["ok"] and abs(ack["res"]["massa_g"] - 0.02) <= 0.005


def test_ler_da_torre_sondas_e_fluorimetro(montar):
    _, hal, c = montar()
    c.cmd("dosar", {"celula": "t", "canal": 1, "massa_g": 8.0})
    tel, ack = c.cmd("ler", {"celula": "t", "canais": ["ph", "temperatura", "massa"]})
    assert set(tel["dados"]) == {"ph_mV", "temperatura_C", "massa_g"} and tel["celula"] == "t"
    assert -80 < tel["dados"]["ph_mV"] < -40          # água do mar, pH ~8
    tel, _ = c.cmd("ler", {"celula": "c", "canais": ["as7341"]})
    assert tel["dados"]["as7341_f8"] == 18342 and len(tel["dados"]) == 10
    tel, _ = c.cmd("ler", {"canais": ["ec"]})
    assert tel["dados"] == {"ec_mS": 53.0}
    _, _, s = montar("sondas")
    tel, ack = s.cmd("ler", {"canais": ["ph", "orp", "temperatura"]})
    assert set(tel["dados"]) == {"ph_mV", "orp_mV", "temperatura_C"} and "celula" not in tel
    assert ack_de(s.cmd("dosar", {"canal": 1, "volume_uL": 10}))["codigo"] == "acao_desconhecida"
    _, hf, f = montar("fluorimetro")
    f.vida_automatica()                                # 150 µL a 12 µL/s = 12,5 s: precisa do sinal de vida
    evt, ack = f.cmd("dosar", {"canal": 4, "volume_uL": 150})
    assert ack["res"] == {"volume_uL": 150, "canal": 4} and evt["dados"]["volume_uL"] == 150
    tel, _ = f.cmd("ler", {"canais": ["opa", "chl"]})
    d = tel["dados"]
    assert set(d) == {"opa_V", "opa_escuro_V", "opa_sinal_V", "chl_V", "chl_escuro_V", "chl_sinal_V"}
    assert abs(d["opa_sinal_V"] - 0.42) < 1e-6 and abs(d["chl_sinal_V"] - 0.31) < 1e-6
    assert hf.leds == {"uv": False, "azul": False}       # os dois apagados no fim
    assert ack_de(f.cmd("dosar", {"canal": 6, "volume_uL": 10}))["codigo"] == "formato"


def test_girar_espera_o_encaixe(montar):
    _, hal, c = montar()
    evt, ack = c.cmd("girar", {"gaveta": 19})
    assert evt["evento"] == "giro_fim" and evt["dados"]["gaveta"] == 19 and ack["res"] == {"gaveta": 19}
    assert ack["t_ms"] >= hal.GIRO_MS


def test_torre_sem_motor_de_giro_recusa_girar(montar):
    n, hal, c = montar()
    hal.tem_giro = False
    assert ack_de(c.cmd("girar", {"gaveta": 3}))["codigo"] == "acao_desconhecida"
    assert "girar" not in n.capacidades()["acoes"]


def test_ocupado_estado_e_parar_durante_uma_acao(montar):
    n, hal, c = montar()
    c.vida_automatica()
    k = len(c.tr.saidas)
    c.no_ms(3000, lambda: c.entrar_cmd("dosar", {"celula": "t", "canal": 6, "massa_g": 0.02}, cid="c-teste-outro"))
    c.no_ms(3500, lambda: c.entrar_cmd("estado", {}, cid="c-teste-est"))
    c.no_ms(4000, lambda: c.entrar_cmd("lavar", {"celula": "t", "ciclos": 2}, cid="c-teste-lavar"))   # o mesmo id
    c.no_ms(6000, lambda: c.entrar_cmd("parar", {}, cid="c-teste-parar"))
    c.entrar_cmd("lavar", {"celula": "t", "ciclos": 2}, cid="c-teste-lavar")
    n.passo()
    msgs = c.saidas(k)
    por_id = {}
    for m in msgs:
        por_id.setdefault(m.get("id"), []).append(m)
    assert por_id["c-teste-outro"][0]["codigo"] == "ocupado"
    est = por_id["c-teste-est"][0]
    assert est["res"]["ocupado"] is True and "c-teste-lavar" not in est["res"]["ultimos_ids"]
    assert por_id["c-teste-parar"][0]["tipo"] == "ack" and por_id["c-teste-parar"][0]["res"]["parou"] == "c-teste-lavar"
    lav = por_id["c-teste-lavar"]
    assert lav[0]["codigo"] == "ocupado"                       # o mesmo id reenviado durante a ação
    assert lav[-1]["tipo"] == "err" and lav[-1]["codigo"] == "intertravamento" and "parar" in lav[-1]["msg"]
    assert not hal.ligados()
    # a ação parada fica na memória: reenviar devolve o mesmo err, sem lavar de novo
    h = len(hal.historico)
    assert ack_de(c.cmd("lavar", {"celula": "t", "ciclos": 2}, cid="c-teste-lavar"))["codigo"] == "intertravamento"
    assert len(hal.historico) == h


def test_todas_as_mensagens_de_uma_sessao_passam_no_contrato(montar):
    _, _, c = montar()
    c.vida_automatica()
    for acao, args in [("lavar", {"celula": "t", "ciclos": 1, "acido": True}), ("purgar", {"celula": "t", "vezes": 1}),
                       ("dosar", {"celula": "t", "canal": 1, "massa_g": 8.2}), ("agitar", {"celula": "t", "rpm": 400}),
                       ("dosar", {"celula": "t", "canal": 6, "massa_g": 0.02}), ("ler", {"celula": "t", "canais": ["ph"]}),
                       ("esvaziar", {"celula": "t", "deixar_mL": 6}), ("lavar", {"celula": "c", "ciclos": 1}),
                       ("parar", {}), ("estado", {})]:
        r = ack_de(c.cmd(acao, args))
        assert r["tipo"] == "ack", (acao, r)
    for linha in c.tr.saidas:
        conferir(linha)
