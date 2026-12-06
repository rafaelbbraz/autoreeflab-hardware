# config_sondas.py — sondas do sump: pH, ORP e temperatura. Só lê: sem bomba, sem célula.
# Hardware: cad/c4_eletroquimica/modelo/LEIAME.md (C4): Pico W + 3 ISCCB-2 isolados com EZO-pH, EZO-ORP e EZO-RTD
# (sonda Micro PT-1000, sem inox). Endereços padrão de fábrica (Atlas Scientific, "I2C mode"): pH 0x63, ORP 0x62, RTD 0x66.
# Pinos do Pico seguem o padrão da torre (GP4/GP5 I2C0): ESTIMADOS até a placa.


class Sondas:
    DEV = "sondas"
    MODELO = "sondas-sump-v1"
    CELULAS = ()
    ACOES = ("ler", "parar", "estado")
    LEITURAS = ("ph", "orp", "temperatura")
    SENSOR_DA_CELULA = ()
    PH_SO_NA = None
    CANAIS = {}
    BOMBAS_POR_CELULA = 1

    I2C_ID, PINO_SDA, PINO_SCL, I2C_FREQ = 0, 4, 5, 100000
    PINO_ONEWIRE = None            # sem 1-Wire: a temperatura vem do EZO-RTD (PT-1000), como no modelo C4
    DS18B20_ROM = {}
    PINO_VAZAMENTO = None          # o modelo C4 não tem laço de vazamento (só sondas, sem bomba); com o pino solto o pull-up leria vazamento
    VAZAMENTO_ABERTO = 1
    PINO_ENCAIXE = None
    EXIGE_ENCAIXE = False
    PINO_AGITADOR = {}
    EZO_PH = 0x63
    EZO_ORP = 0x62
    EZO_RTD = 0x66                 # Atlas EZO-RTD, endereço padrão 102 (0x66)

    WDT_MS = 8000
    VIDA_MAX_MS = 5000
    PERIODO_MS = 20
    PH_E0_MV = 0.0
