"""Shim do `utime` do MicroPython para rodar o firmware no PC (CPython). SÓ PARA O PC: não vai para o Pico.

Dois modos:
- real (padrão): ticks_ms() é o relógio monotônico do sistema; sleep_ms() dorme de verdade;
- falso (testes): usar_falso() → o tempo só anda em sleep_ms() ou avancar(ms). Os intertravamentos ficam
  determinísticos (5 s sem sinal de vida = 5000 ms de relógio falso, sem esperar).
Como no Pico, ticks_ms() dá a volta em 2**30 (TICKS_PERIOD): o firmware só pode usar ticks_diff/ticks_add."""
import time as _time

TICKS_PERIOD = 1 << 30
_falso = None          # None = relógio real; int = ms do relógio falso
_ganchos = []          # funções chamadas a cada avanço do relógio falso (ex.: a central falsa manda `vida`)


def usar_falso(inicio_ms=TICKS_PERIOD - 10_000):
    """liga o relógio falso; começa 10 s antes da volta do contador, para pegar erro de ticks sem ticks_diff"""
    global _falso
    _falso = inicio_ms
    del _ganchos[:]


def usar_real():
    global _falso
    _falso = None
    del _ganchos[:]


def ao_avancar(f):
    _ganchos.append(f)


def avancar(ms):
    global _falso
    if _falso is None:
        _time.sleep(ms / 1000)
        return
    if not _ganchos:
        _falso += int(ms)
        return
    for _ in range(int(ms)):        # de 1 em 1 ms: os ganchos veem cada instante
        _falso += 1
        for g in list(_ganchos):
            g()


def ticks_ms():
    if _falso is not None:
        return _falso % TICKS_PERIOD
    return int(_time.monotonic() * 1000) % TICKS_PERIOD


def ticks_add(t, d):
    return (t + d) % TICKS_PERIOD


def ticks_diff(a, b):
    d = (a - b) % TICKS_PERIOD
    return d - TICKS_PERIOD if d >= TICKS_PERIOD // 2 else d


def sleep_ms(ms):
    if ms > 0:
        avancar(ms)


def sleep(s):
    sleep_ms(int(s * 1000))


def time():
    return _time.time()
