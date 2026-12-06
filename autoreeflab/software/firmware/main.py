# main.py — entrada no Raspberry Pi Pico W (MicroPython). Copiar junto com a pasta arl/ e um config_local.py
# (ver config_local_exemplo.py e o README). Sem config_local.py, não liga nada e avisa no REPL.
import utime
from arl import inicio
from arl.hal_pico import HalPico
from arl.wifi import WiFi, TransporteWiFi

try:
    import config_local as L
except ImportError:
    L = None
    print("AutoReefLab: falta config_local.py (INSTRUMENTO, WIFI_SSID, WIFI_SENHA); nada foi ligado")

def avisos(L):
    """T210: o Pico W dos avisos da central de energia (arl/avisos.py): lê os 4 sinais, manda para a tela e, com a
    tela calada e alarme ativo, vai pelo Wi-Fi da casa direto para a nuvem."""
    import network
    from machine import Pin, WDT, UART
    from arl import tempo
    from arl.avisos import Avisador
    from arl.avisos_rede import para_tela, para_nuvem, trocar_rede
    from arl.config_avisos import Avisos as C
    from arl.drs_modbus import DRS
    pinos = {p: Pin(p, Pin.IN) for p, _ in C.SINAIS.values()}        # pull-up externo de 2,2 kΩ (T171)
    wlan = network.WLAN(network.STA_IF); wlan.active(True)
    rede = trocar_rede(wlan, {"lab": (L.WIFI_SSID, L.WIFI_SENHA), "casa": (L.CASA_SSID, L.CASA_SENHA)}, tempo.agora, tempo.desde, tempo.dormir)
    rede("lab")
    av = Avisador(C, ler=lambda p: pinos[p].value(), para_tela=para_tela(L.TELA_HOST, getattr(L, "PORTA_AVISOS", 7071), C.DEV),
                  para_nuvem=para_nuvem(L.NUVEM_URL, L.NUVEM_TOKEN, C.DEV), rede=rede,
                  bateria=DRS(UART(C.RS485_UART, C.RS485_BAUD, tx=Pin(C.RS485_TX), rx=Pin(C.RS485_RX), timeout=10),
                              None if C.RS485_DIR is None else Pin(C.RS485_DIR, Pin.OUT, value=0), dormir=tempo.dormir).ler)    # T218
    wdt = WDT(timeout=C.WDT_MS)
    print("AutoReefLab avisos: lendo", ", ".join(C.SINAIS))
    while True:
        t0 = tempo.agora()
        av.passo()
        wdt.feed()
        tempo.dormir(C.LEITURA_MS - tempo.desde(t0))


if L is not None and getattr(L, "INSTRUMENTO", "") == "avisos":
    avisos(L)
elif L is not None:
    cfg = inicio.config(L.INSTRUMENTO)
    hal = HalPico(cfg)
    wifi = WiFi(L.WIFI_SSID, L.WIFI_SENHA, getattr(L, "NOME", "arl-" + cfg.DEV))
    nucleo = inicio.montar(cfg, hal, TransporteWiFi(wifi, getattr(L, "PORTA", 7070)))
    print("AutoReefLab", cfg.DEV, nucleo.boot)
    nucleo.rodar()
