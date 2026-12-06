# config_avisos.py — o Pico W dos avisos da central de energia (C8, T186/T207/T209).
# Hardware: cad/c8_central/LEIAME.md e modelo/LEIAME.md: 4 × Finder 38.81 (relé de estado sólido de trilho, saída
# 6 A / 24 V DC, queda ≤ 0,4 V) com as saídas (terminal 13) nos GP2–GP5, comum (14) no GND, pull-up de 2,2 kΩ a 3,3 V
# (1,5 mA ≥ 1 mA mínimo do 38.81). Saída conduzindo = pino em 0; saída aberta = pino em 1 (pull-up).
# O que liga cada 38.81 (e por isso o nível que quer dizer "alarme"):
#   AC_OK    : contato "AC fail" da DRS-480-24, fechado com rede ("ON: AC OK") → 38.81 conduz → 0 = normal, 1 = FALTA DE LUZ
#   BAT_OK   : contato "Battery low" da DRS, fechado com bateria boa ("ON: Battery OK") → 0 = normal, 1 = BATERIA BAIXA
#   RELE_ON  : em paralelo com a bobina do 38.51 (laço fechado = bobina energizada) → 0 = normal, 1 = RELÉ CORTADO
#   FONTE_PARADA (T223): contato seco Alarm1 do DRDN40 (30 V / 1 A), fechado com a entrada 1 (DRS) boa
#   VAZAMENTO: no contato NF (11-12) do 72.01, que fecha quando um sensor molha (ou o 72.01 fica sem energia)
#              → 0 = VAZAMENTO, 1 = normal (o único que é alarme em 0)
# Pinos: ESTIMADOS até a placa (GP2–GP5 livres no Pico W; GP0/1 ficam para a UART de depuração).
# T218/T219: a carga da bateria vem da DRS-480 por Modbus RTU (arl/drs_modbus.py) pelo conversor isolado Waveshare TTL TO
# RS485 (B) no trilho (3,3–5 V, bornes VCC GND TXD RXD, sem pino de direção: ele vira sozinho) na UART1 (GP8 = TX → RXD do
# conversor, GP9 = RX ← TXD), 115 200 8N1 (manual da DRS, T216). Pinos ESTIMADOS até a placa.


class Avisos:
    DEV = "avisos"
    MODELO = "avisos-central-v1"
    # nome: (pino, nível que é alarme)
    SINAIS = {
        "falta_de_luz": (2, 1),
        "bateria_baixa": (3, 1),
        "rele_cortado": (4, 1),
        "vazamento": (5, 0),
        "fonte_parada": (6, 1),    # T223: contato "DC OK" da entrada 1 (DRS) do Mean Well DRDN40-24, seco, no GP6 com o
                                   # pull-up: fechado = a DRS entrega (0); aberto = a DRS parou e a bateria assumiu direto (1)
    }
    LEITURA_MS = 100               # lê os 4 pinos a cada 100 ms
    FIRME = 3                      # 3 leituras iguais seguidas (300 ms) para aceitar uma mudança: tira repique
    # a tela (Edge) confirma cada aviso; sem confirmação o Pico tenta de novo e, com alarme ativo e a tela calada por
    # TELA_CALADA_MS, passa para o Wi-Fi da casa e manda direto para a nuvem
    REENVIO_MS = 5000
    TELA_CALADA_MS = 60000
    VOLTA_LAB_MS = 300000          # depois de entregar na nuvem, volta à rede da tela; tenta a tela de novo a cada 5 min
    WDT_MS = 8000
    # T218: bateria (Modbus da DRS). A leitura completa leva ~6 × 7 ms; vai para a tela junto da fila a cada BATERIA_MS.
    BATERIA_MS = 60000
    RS485_UART = 1
    RS485_TX, RS485_RX = 8, 9
    RS485_DIR = None               # T219: o conversor escolhe a direção sozinho
    RS485_BAUD = 115200
