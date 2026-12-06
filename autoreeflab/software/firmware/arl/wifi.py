# wifi.py — Wi-Fi do Pico W (rede `network`, MicroPython) com reconexão, e o servidor TCP por cima.
# A central (Edge) conecta em <nome>.local:7070 ou no IP fixo do roteador (o MicroPython do rp2 responde o nome do
# host por mDNS; anunciar o serviço `_autoreeflab._tcp` fica pendente, ver README).
import network
from arl import tempo
from arl.transporte import ServidorTCP

ESPERA_MIN_MS, ESPERA_MAX_MS = 1000, 30000


class WiFi:
    def __init__(self, ssid, senha, nome):
        self.ssid, self.senha = ssid, senha
        try:
            network.hostname(nome)
        except Exception:
            pass                         # firmware antigo sem network.hostname
        self.wlan = network.WLAN(network.STA_IF)
        self.wlan.active(True)
        self.espera = ESPERA_MIN_MS
        self.tentou = None
        self.estava = False

    def manter(self):
        """chamar a cada volta. Devolve True quando a rede ACABOU de (re)conectar (reabrir o servidor)."""
        if self.wlan.isconnected():
            voltou = not self.estava
            self.estava, self.espera = True, ESPERA_MIN_MS
            return voltou
        self.estava = False
        if self.tentou is None or tempo.desde(self.tentou) > self.espera:
            self.tentou = tempo.agora()
            self.espera = min(self.espera * 2, ESPERA_MAX_MS)     # 1, 2, 4 … 30 s entre tentativas
            try:
                self.wlan.disconnect()
            except Exception:
                pass
            self.wlan.connect(self.ssid, self.senha)
        return False

    def ip(self):
        return self.wlan.ifconfig()[0]


class TransporteWiFi(ServidorTCP):
    """o servidor TCP que reabre o socket quando o Wi-Fi volta"""

    def __init__(self, wifi, porta=7070):
        ServidorTCP.__init__(self, porta)
        self.wifi = wifi

    def proximo(self):
        if self.wifi.manter():
            self.abrir()
        if not self.wifi.estava:
            return None
        return ServidorTCP.proximo(self)
