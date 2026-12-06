"""Shim do `network` do MicroPython para o PC. SÓ PARA O PC: no PC a rede já existe, então o Wi-Fi "conecta" na hora."""
STA_IF, AP_IF = 0, 1
_nome = "arl"


def hostname(n=None):
    global _nome
    if n is None:
        return _nome
    _nome = n


class WLAN:
    def __init__(self, interface=STA_IF):
        self._ativo, self._ligado = False, False
        self.cair = False            # testes: simula o roteador caindo

    def active(self, a=None):
        if a is None:
            return self._ativo
        self._ativo = bool(a)

    def connect(self, ssid=None, senha=None):
        self._ligado = self._ativo and not self.cair

    def disconnect(self):
        self._ligado = False

    def isconnected(self):
        return self._ligado and not self.cair

    def status(self, *a):
        return 3 if self.isconnected() else 0

    def ifconfig(self):
        return ("127.0.0.1", "255.0.0.0", "127.0.0.1", "127.0.0.1")
