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

if L is not None:
    cfg = inicio.config(L.INSTRUMENTO)
    hal = HalPico(cfg)
    wifi = WiFi(L.WIFI_SSID, L.WIFI_SENHA, getattr(L, "NOME", "arl-" + cfg.DEV))
    nucleo = inicio.montar(cfg, hal, TransporteWiFi(wifi, getattr(L, "PORTA", 7070)))
    print("AutoReefLab", cfg.DEV, nucleo.boot)
    nucleo.rodar()
