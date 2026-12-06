# config_fluorimetro.py — fluorímetro C6 (amônia por OPA e clorofila a): 5 minis, cubeta de quartzo Hellma 176.766-QS.
# Segue o modelo ../../../cad/c6_fluorescencia/modelo/LEIAME.md (rodada C6b, 05/12/2026):
#  - placa A própria: ADS1220 (SPI) lê 2 OPT101 e 2 fontes de corrente acendem um LED por vez;
#  - LED UV 365 nm (Roithner XSL-365-5E) + detector atrás do 420/10  → canal "opa" (amônia; Holmes et al. 1999);
#  - LED azul 437 nm (Roithner LED430-01) + detector atrás do RG665    → canal "chl" (clorofila; Welschmeyer 1994);
#    a esfera de rubi soma um sinal fixo ao "chl": sai junto com o branco e acompanha a deriva;
#  - 3 Pololu DRV8833 #2130 ligados direto ao Pico W (sem MCP23017): 5 minis, 1 canal de reserva;
#  - sem sensor de temperatura e sem laço de vazamento no modelo (a temperatura vem das sondas C4).
# PINOS: o modelo ainda não fixa a pinagem da placa A. Os GPIO abaixo são uma PROPOSTA coerente com o RP2040
# (SPI0 em GP16–19, datasheet do Pico W, "Pinout"); conferir quando a placa for desenhada.
# Dose por VOLUME (contrato: no fluorímetro, `volume_uL`), por tempo com a vazão calibrada de cada mini.


class Fluorimetro:
    DEV = "fluorimetro"
    MODELO = "fluorimetro-v1"
    CELULAS = ()
    ACOES = ("dosar", "lavar", "esvaziar", "ler", "purgar", "parar", "estado")
    LEITURAS = ("opa", "chl")
    SENSOR_DA_CELULA = ()
    PH_SO_NA = None
    # canal: (nome, célula, tipo), na ordem do painel (esquerda → direita, LEIAME C6b). A cubeta é uma só (célula None).
    CANAIS = {1: ("descarte", None, "descarte"), 2: ("amostra", None, "amostra"), 3: ("OPA", None, "reagente"),
              4: ("padrão de amônio", None, "reagente"), 5: ("RO", None, "ro")}
    BOMBAS_POR_CELULA = 1          # uma cubeta: uma bomba de cada vez
    AMOSTRA = {None: 2}
    RO = {None: 5}
    DESCARTE = {None: 1}

    # leitura: (LED que acende, entrada do ADS1220 com o OPT101 daquele filtro)
    METODOS = {"opa": ("uv", 0), "chl": ("azul", 1)}

    I2C_ID, PINO_SDA, PINO_SCL, I2C_FREQ = 0, 4, 5, 100000    # livre (nada no I²C neste instrumento)
    MCP23017 = ()
    TCA9548A = None
    PINOS_MINI = {1: (0, 1), 2: (2, 3), 3: (6, 7), 4: (8, 9), 5: (10, 11)}   # IN1/IN2 de cada DRV8833 (PROPOSTA)
    SPI_ID, PINO_SCK, PINO_MOSI, PINO_MISO = 0, 18, 19, 16
    PINO_CS, PINO_DRDY = 17, 20
    ADS1220_VREF_V = 3.3           # VREF = AVDD da placa A (3,3 V: ESTIMADO até a placa existir)
    PINO_LED = {"uv": 21, "azul": 22}   # habilita a fonte de corrente de cada LED (PROPOSTA)
    PINO_ONEWIRE = None
    DS18B20_ROM = {}
    PINO_VAZAMENTO = None
    VAZAMENTO_ABERTO = 1
    PINO_ENCAIXE = None
    EXIGE_ENCAIXE = False
    PINO_AGITADOR = {}

    WDT_MS = 8000
    VIDA_MAX_MS = 5000
    PERIODO_MS = 20
    # C6d (06/12): o canal 5 (RO) puxa da linha de RO do laboratório, como a torre; só OPA e padrão ficam em frascos (berço de fora)
    UL_S = {1: 12.0, 2: 12.0, 3: 12.0, 4: 12.0, 5: 12.0}   # µL/s de cada mini (calibrar; monitor-diy UL_S_PADRAO)
    TEMPO_MAX_S = {"amostra": 600, "ro": 600, "descarte": 900, "reagente": 60}
    FATOR_TEMPO = 1.0              # a dose por tempo É o tempo previsto; o limite fica no TEMPO_MAX_S
    FOLGA_TEMPO_S = 2
    VOLUME_MAX_UL = 3000           # cubeta de 220 µL + coletor e linhas (ESTIMADO); o excesso sai pelo descarte
    LAVAR_UL = 2000
    ESVAZIAR_S = 300
    LEITURA_LED_MS = 200           # LED aceso e estável antes do disparo do ADS1220
