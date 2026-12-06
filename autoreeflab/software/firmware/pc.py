#!/usr/bin/env python3
"""Roda o firmware no PC (CPython) com a HAL FALSA, escutando TCP. Para testes e para o Edge conversar com ele:

    ../.venv/bin/python pc.py --instrumento torre --porta 7070

Escreve "PORTA <n>" na saída quando estiver escutando (com --porta 0 o sistema escolhe)."""
import argparse
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(AQUI, "shims"), AQUI]

from arl import inicio  # noqa: E402
from arl.hal_falsa import HalFalsa  # noqa: E402
from arl.transporte import ServidorTCP  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser(description="firmware AutoReefLab no PC (HAL falsa)")
    p.add_argument("--instrumento", default="torre", choices=["torre", "sondas", "fluorimetro"])
    p.add_argument("--porta", type=int, default=7070)
    p.add_argument("--vida-ms", type=int, default=None, help="troca o VIDA_MAX_MS (teste)")
    p.add_argument("--rapido", action="store_true", help="lavagem, assentamento e esvaziamento curtos (teste)")
    a = p.parse_args(argv)
    cfg = inicio.config(a.instrumento)
    if a.vida_ms:
        cfg.VIDA_MAX_MS = a.vida_ms
    vazao = None
    if a.rapido:
        cfg.LAVAR_AGITA_S, cfg.ESVAZIA_PARADO_S, cfg.ASSENTAR_MS = 1, 2, 150
    tr = ServidorTCP(a.porta, "127.0.0.1").abrir()
    n = inicio.montar(cfg, HalFalsa(cfg, vazao=vazao), tr)
    print("PORTA", tr.porta_real(), n.boot, flush=True)
    try:
        n.rodar()
    except KeyboardInterrupt:
        pass
    finally:
        tr.fechar()


if __name__ == "__main__":
    main()
