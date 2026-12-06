# config_torre.py — torre dupla D4 (células t e c, 29 minis em 8 cassetes, 20 gavetas). Pinos, endereços e limites.
#
# Fontes:
#  - canais, célula, nome: contrato/schemas/torre.mapa.json (gerado de monitor-diy/torre_dupla/modelo/torre.scad, D4).
#    tests/test_config.py confere que CANAIS aqui é igual ao mapa do contrato;
#  - pinos do Pico W: monitor-diy/circuito_simples/LEIAME.md (rodada 18: GP4/GP5 I2C0, GP6 1-Wire, GP7 vazamento,
#    GP10 agitador da câmara, GP15 reed do encaixe);
#  - I2C da torre dupla: monitor-diy/torre_dupla/VERSOES.md (D3): 4 MCP23017 em 0x20–0x23 e EZO-pH/EC no barramento
#    principal; TCA9548A em 0x70 com canal 0 = célula T (AS7341 + NAU7802) e canal 1 = célula C;
#  - endereços fixos: AS7341 0x39 (ams DS000504), NAU7802 0x2A (Nuvoton NAU7802 datasheet), TCA9548A 0x70–0x77 (TI
#    SCPS207), MCP23017 0x20–0x27 (Microchip DS20001952), EZO-pH 0x63 e EZO-EC 0x64 (Atlas Scientific, padrão de fábrica).
# O que não tem fonte está marcado ESTIMADO.


class Torre:
    DEV = "torre"
    MODELO = "torre-dupla-D4"
    CELULAS = ("t", "c")
    ACOES = ("dosar", "lavar", "agitar", "esvaziar", "ler", "girar", "purgar", "parar", "estado")
    LEITURAS = ("ph", "temperatura", "massa", "as7341", "ec")    # canais do `ler`
    SENSOR_DA_CELULA = ("ph", "temperatura", "massa", "as7341")  # exigem `celula`; ph só na t
    PH_SO_NA = "t"
    N_GAVETAS = 20

    # canal: (nome, célula, tipo). Tipo: amostra, ro, descarte, hcl, tris, reagente. Igual a torre.mapa.json.
    CANAIS = {
        1: ("amostra T", "t", "amostra"), 2: ("RO T", "t", "ro"), 3: ("descarte T", "t", "descarte"),
        4: ("HCl → T", "t", "hcl"), 5: ("KH IND", "t", "reagente"), 6: ("KH TIT", "t", "reagente"),
        7: ("Ca 1", "t", "reagente"), 8: ("Ca 2", "t", "reagente"), 9: ("Mg A", "t", "reagente"),
        10: ("Mg B", "t", "reagente"), 11: ("Mg TIT", "t", "reagente"), 12: ("HCl → C", "c", "hcl"),
        13: ("amostra C", "c", "amostra"), 14: ("RO C", "c", "ro"), 15: ("descarte C", "c", "descarte"),
        16: ("PO4 A", "c", "reagente"), 17: ("PO4 B", "c", "reagente"), 18: ("NO3 A", "c", "reagente"),
        19: ("NO3 B", "c", "reagente"), 20: ("NO3 C", "c", "reagente"), 21: ("K-1", "c", "reagente"),
        22: ("K-2", "c", "reagente"), 23: ("K-3", "c", "reagente"), 24: ("IODO", "c", "reagente"),
        25: ("Si 1a", "c", "reagente"), 26: ("Si 1b", "c", "reagente"), 27: ("Si 2", "c", "reagente"),
        28: ("Si RED", "c", "reagente"), 29: ("Tris", "t", "tris"),
    }
    BOMBAS_POR_CELULA = 1          # torre.mapa.json "bombas_por_celula": nunca 2 bombas na mesma célula
    AMOSTRA = {"t": 1, "c": 13}
    RO = {"t": 2, "c": 14}
    DESCARTE = {"t": 3, "c": 15}
    HCL = {"t": 4, "c": 12}

    # ------------------------------------------------------------------ pinos (Pico W, numeração GPx)
    I2C_ID, PINO_SDA, PINO_SCL, I2C_FREQ = 0, 4, 5, 100000   # 100 kHz: cabo de ~20–30 cm até as placas
    PINO_ONEWIRE = 6               # 2 × DS18B20 (um por célula) no mesmo fio
    DS18B20_ROM = {"t": None, "c": None}   # código ROM de 64 bits de cada célula (hex); None = ordem do scan, ESTIMADO
    PINO_VAZAMENTO = 7             # laço NC em série (doc 04 §1); pull-up: laço aberto = 1 = vazamento
    VAZAMENTO_ABERTO = 1
    PINO_ENCAIXE = 15              # reed da base giratória; pull-up: 0 = torre no encaixe (REQUISITOS G4)
    ENCAIXE_OK = 0
    EXIGE_ENCAIXE = True           # não dosa nem pesa fora do encaixe
    PINO_AGITADOR = {"t": 10, "c": 22}      # GP10 = câmara (circuito_simples); célula C no GP22 (livre): ESTIMADO
    AGITA_PWM_HZ = 200
    RPM_MAX = 1500                 # rpm do contrato → duty = rpm / RPM_MAX (ventoinha 25 mm; ESTIMADO)
    PINO_GIRO = None               # a torre gira à mão (lazy susan + pino de esfera): sem motor de giro

    # ------------------------------------------------------------------ I2C
    MCP23017 = (0x20, 0x21, 0x22, 0x23)     # U1–U4: 8 minis cada (2 IN de DRV8833 por mini)
    TCA9548A = 0x70
    TCA_CANAL = {"t": 0, "c": 1}
    AS7341 = 0x39                  # atrás do TCA9548A
    NAU7802 = 0x2A                 # atrás do TCA9548A
    EZO_PH = 0x63                  # célula t
    EZO_EC = 0x64                  # célula de fluxo na linha da amostra (uma só)

    # ------------------------------------------------------------------ vigias e intertravamentos
    WDT_MS = 8000                  # RP2040: máximo 8388 ms (MicroPython machine.WDT, porta rp2)
    VIDA_MAX_MS = 5000             # sem sinal da central por 5 s → estado seguro (doc 04 §4, ESTIMADO)
    PERIODO_MS = 20                # laço principal / passo de vigia durante uma ação
    MASSA_MAX_G = 40.0             # conteúdo máximo da célula (ESTIMADO: conferir com o frasco da câmara)
    # tempo máximo de UMA bomba ligada sem parar, por tipo (s). As minis dão ~12 µL/s (monitor-diy/firmware_pico,
    # UL_S_PADRAO, ESTIMADO até a bancada): 8 g de amostra levam ~11 min.
    VAZAO_NOMINAL_G_S = {"amostra": 0.012, "ro": 0.012, "descarte": 0.012, "hcl": 0.012, "tris": 0.012, "reagente": 0.012}
    TEMPO_MAX_S = {"amostra": 1200, "ro": 1200, "descarte": 2400, "hcl": 600, "tris": 1200, "reagente": 120}
    FATOR_TEMPO = 3.0              # por dose: no máximo 3 × o tempo previsto pela vazão nominal + FOLGA_TEMPO_S
    FOLGA_TEMPO_S = 10

    # ------------------------------------------------------------------ dose gravimétrica (monitor-diy/firmware_pico)
    FRACAO_ABERTA = 0.8            # contínua até 80 % do alvo, depois pulsos lendo a balança
    PULSO_MS = 80
    ASSENTAR_MS = 400              # a gota cai e a balança assenta (agitador parado)
    MAX_PULSOS = 60
    TOL_DOSE_G = 0.005             # tolerância da dose: max(TOL_DOSE_G, TOL_DOSE_REL × alvo) (ESTIMADO)
    TOL_DOSE_REL = 0.05
    G_POR_ML = 1.0                 # água do mar ~1,025; o protocolo fala em mL ao esvaziar (ESTIMADO)

    # ------------------------------------------------------------------ outras ações (ESTIMADO)
    LAVAR_G = 10.0                 # água de cada ciclo de lavagem
    LAVAR_AGITA_S = 10
    LAVAR_RPM = 600
    PURGA_G = 2.0                  # amostra puxada e descartada por purga
    ESVAZIA_PARADO_S = 15          # a massa parou de cair por 15 s: a sucção chegou no fundo
    ESVAZIA_TOL_G = 0.2
    GIRO_MAX_S = 120               # espera do giro até o encaixe (REQUISITOS G4)

    # ------------------------------------------------------------------ pH
    # O EZO-pH entrega pH (já com a calibração dele), não mV. O contrato quer o bruto em mV. Até trocar por uma frente
    # que dê mV (ADC isolado) ou o EZO ser deixado sem calibração, o firmware devolve mV = −S·(pH − 7) com S de Nernst
    # na temperatura da célula. ESTIMADO / PENDENTE (README).
    PH_E0_MV = 0.0


def mcp_do_canal(k, n_chips=4):
    """mini k (1–32) → (chip, porta, bit IN1, bit IN2). 8 minis por MCP23017, 4 por porta, na ordem dos cassetes
    (cassete de trás = DRV 1–2 = canais 1–4, os outros em ordem: torre.scad, PLACA DA COROA). ESTIMADO até a placa."""
    if not 1 <= k <= 8 * n_chips:
        raise ValueError("canal fora do expansor")
    j = (k - 1) % 8
    return ((k - 1) // 8, "A" if j < 4 else "B", 2 * (j % 4), 2 * (j % 4) + 1)
