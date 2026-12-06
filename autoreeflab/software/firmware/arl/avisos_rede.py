# avisos_rede.py — T210: as 3 funções de rede que o Avisador (arl/avisos.py) recebe, para o Pico W de verdade.
#  - para_tela(avisos): conecta na tela (o Edge, ponto de acesso do laboratório) em TELA_HOST:PORTA_AVISOS, manda UMA
#    linha JSON {"tipo":"avisos","dev":..,"itens":[{sinal, ativo, seq}..]} e espera a linha {"ok":true} (confirmação);
#  - para_nuvem(avisos): POST HTTPS em NUVEM_URL com o token do aparelho; aceito = HTTP 2xx;
#  - rede("lab" | "casa"): troca o Wi-Fi do Pico entre a rede da tela e a da casa (espera até CONECTA_MS).
# Tudo com tempo-limite curto: o laço do Avisador não pode travar (o watchdog reinicia o Pico em WDT_MS).
import json

try:
    import usocket as socket
except ImportError:
    import socket

TIMEOUT_S = 2
CONECTA_MS = 10000

try:
    import os as _os
    BOOT = "".join("%02x" % b for b in _os.urandom(4))     # sorteado a cada partida: o Edge sabe quando o seq recomeça
except Exception:
    import random as _r
    BOOT = "%08x" % _r.getrandbits(32)


def mensagem(dev, avisos, bateria=None):
    m = {"tipo": "avisos", "dev": dev, "boot": BOOT, "itens": avisos}
    if bateria:
        m["bateria"] = bateria              # T218: leitura da DRS (drs_modbus.DRS.ler)
    return (json.dumps(m) + "\n").encode()


def para_tela(host, porta, dev, timeout=TIMEOUT_S):
    def enviar(avisos, bateria=None):
        s = None
        try:
            ai = socket.getaddrinfo(host, porta)[0][-1]
            s = socket.socket(); s.settimeout(timeout); s.connect(ai)
            s.send(mensagem(dev, avisos, bateria))
            buf = b""
            while not buf.endswith(b"\n") and len(buf) < 256:
                c = s.recv(64)
                if not c:
                    break
                buf += c
            return json.loads(buf.decode().strip() or "{}").get("ok") is True
        except Exception:
            return False
        finally:
            if s is not None:
                try:
                    s.close()
                except Exception:
                    pass
    return enviar


def para_nuvem(url, token, dev, post=None):
    if post is None:
        try:
            import requests as _r
        except ImportError:
            import urequests as _r
        post = _r.post

    def enviar(avisos):
        try:
            r = post(url, data=mensagem(dev, avisos), headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
            ok = 200 <= r.status_code < 300
            try:
                r.close()
            except Exception:
                pass
            return ok
        except Exception:
            return False
    return enviar


def trocar_rede(wlan, redes, agora, desde, dormir):
    """redes = {"lab": (ssid, senha), "casa": (ssid, senha)}"""
    def rede(nome):
        ssid, senha = redes[nome]
        try:
            wlan.disconnect()
        except Exception:
            pass
        wlan.connect(ssid, senha)
        t0 = agora()
        while not wlan.isconnected() and desde(t0) < CONECTA_MS:
            dormir(100)
        return wlan.isconnected()
    return rede
