# inicio.py — monta um instrumento: configuração + HAL + transporte + ações → Nucleo.
from arl.nucleo import Nucleo
from arl.acoes import ACOES


def config(nome):
    if nome == "torre":
        from arl.config_torre import Torre
        return Torre()
    if nome == "sondas":
        from arl.config_sondas import Sondas
        return Sondas()
    if nome == "fluorimetro":
        from arl.config_fluorimetro import Fluorimetro
        return Fluorimetro()
    raise ValueError("instrumento desconhecido: %s" % nome)


def montar(cfg, hal, transporte):
    return Nucleo(cfg, hal, transporte, ACOES[cfg.DEV])
