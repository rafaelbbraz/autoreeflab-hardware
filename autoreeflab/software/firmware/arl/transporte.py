# transporte.py — linhas JSON (NDJSON, `\n` no fim) entre a central e o instrumento.
#
# ServidorTCP: o instrumento escuta na porta 7070 e a central (Edge) conecta (edge/transporte.py, TransporteWiFi).
# Um cliente por vez: uma conexão nova substitui a antiga (a central reconectou). Socket sem bloqueio, então o mesmo
# código roda no MicroPython (Pico W, lwIP) e no CPython (testes no PC).
# Memoria: o mesmo formato, em memória, para os testes de unidade.
#
# proximo() devolve ("conectou", endereço), ("linha", bytes), ("grande", None) ou None (nada agora).
import socket
import errno
from arl import tempo

CONECTOU, LINHA, GRANDE = "conectou", "linha", "grande"
MAX_LINHA = 4096
_ESPERA = (errno.EAGAIN, getattr(errno, "EWOULDBLOCK", errno.EAGAIN), getattr(errno, "ETIMEDOUT", 110))


class ServidorTCP:
    def __init__(self, porta=7070, host="0.0.0.0"):
        self.porta, self.host = porta, host
        self.srv = self.cli = None
        self.buf = b""
        self.fila = []
        self.conexoes = 0

    def abrir(self):
        self.fechar()
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(socket.getaddrinfo(self.host, self.porta)[0][-1])
        s.listen(1)
        s.setblocking(False)
        self.srv = s
        return self

    def porta_real(self):
        try:
            return self.srv.getsockname()[1]
        except Exception:
            return self.porta

    def fechar(self):
        self._largar()
        if self.srv is not None:
            try:
                self.srv.close()
            except OSError:
                pass
            self.srv = None

    def _largar(self):
        if self.cli is not None:
            try:
                self.cli.close()
            except OSError:
                pass
        self.cli, self.buf = None, b""

    def _aceitar(self):
        if self.srv is None:
            return
        try:
            c, end = self.srv.accept()
        except OSError:
            return
        self._largar()               # a central reconectou: a conexão velha sai
        c.setblocking(False)
        self.cli = c
        self.conexoes += 1
        self.fila.append((CONECTOU, end))

    def _ler(self):
        if self.cli is None:
            return
        for _ in range(8):           # até 8 × 512 bytes por volta
            try:
                d = self.cli.recv(512)
            except OSError as e:
                if e.args and e.args[0] in _ESPERA:
                    return
                self._largar()
                return
            if not d:                # a central fechou
                self._largar()
                return
            self.buf += d
            while b"\n" in self.buf:
                i = self.buf.index(b"\n")
                linha, self.buf = self.buf[:i], self.buf[i + 1:]
                if linha.strip():
                    self.fila.append((LINHA, linha))
            if len(self.buf) > MAX_LINHA:
                self.buf = b""
                self.fila.append((GRANDE, None))

    def proximo(self):
        if not self.fila:
            self._aceitar()
            self._ler()
        return self.fila.pop(0) if self.fila else None

    def enviar(self, linha):
        """manda uma linha; sem central conectada, ela se perde (a central reenvia o mesmo id)"""
        if self.cli is None:
            return False
        dados = (linha + "\n").encode("utf-8")
        t0 = tempo.agora()
        while dados:
            try:
                n = self.cli.send(dados)
                dados = dados[n:]
            except OSError as e:
                if e.args and e.args[0] in _ESPERA and tempo.desde(t0) < 2000:
                    tempo.dormir(2)
                    continue
                self._largar()
                return False
        return True


class Memoria:
    """transporte em memória para os testes: `entrar(linha)` simula a central mandando; `saidas` guarda o que saiu."""

    def __init__(self):
        self.fila = []
        self.saidas = []
        self.ligado = True

    def conectar(self):
        self.fila.append((CONECTOU, ("memoria", 0)))

    def entrar(self, linha):
        self.fila.append((LINHA, linha if isinstance(linha, bytes) else linha.encode("utf-8")))

    def proximo(self):
        return self.fila.pop(0) if self.fila else None

    def enviar(self, linha):
        if self.ligado:
            self.saidas.append(linha)
        return self.ligado
