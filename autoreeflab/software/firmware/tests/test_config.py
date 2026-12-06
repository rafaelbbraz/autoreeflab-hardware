"""Configuração por instrumento = mapa do contrato; HAL do Pico importável e ligada certo; código no subconjunto do
MicroPython (compila no mpy-cross, sem módulos que o Pico não tem)."""
import glob
import os
import re
import shutil
import subprocess

import pytest

import validar
from arl.config_torre import Torre, mcp_do_canal
from arl import inicio

FIRMWARE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICO = sorted(glob.glob(os.path.join(FIRMWARE, "arl", "*.py")) + glob.glob(os.path.join(FIRMWARE, "arl", "drivers", "*.py"))
              + [os.path.join(FIRMWARE, "main.py"), os.path.join(FIRMWARE, "config_local_exemplo.py")])
SO_PC = {"hal_falsa.py"}        # roda só no PC (CPython)


def test_canais_da_torre_iguais_ao_mapa_do_contrato():
    mapa = validar.mapa_torre()
    assert {c["canal"]: (c["nome"], c["celula"]) for c in mapa["canais"]} == {k: (v[0], v[1]) for k, v in Torre.CANAIS.items()}
    assert Torre.BOMBAS_POR_CELULA == mapa["bombas_por_celula"] == 1
    assert Torre.N_GAVETAS == mapa["gavetas"]
    ext = {c["canal"] for c in mapa["canais"] if c["frasco_externo"]}
    assert ext == {k for k, v in Torre.CANAIS.items() if v[2] in ("hcl", "tris")}


def test_cada_mini_tem_seus_2_bits():
    usados = set()
    for k in range(1, 30):
        chip, porta, b1, b2 = mcp_do_canal(k)
        assert 0 <= chip < len(Torre.MCP23017) and b2 == b1 + 1
        for b in (b1, b2):
            assert (chip, porta, b) not in usados
            usados.add((chip, porta, b))
    with pytest.raises(ValueError):
        mcp_do_canal(33)


class I2CFalso:
    def __init__(self):
        self.regs = {}
        self.escritas = []

    def writeto_mem(self, end, reg, buf):
        self.regs[(end, reg)] = buf[0]
        self.escritas.append((end, reg, buf[0]))

    def writeto(self, end, buf):
        self.escritas.append((end, None, buf[0]))


def test_hal_pico_liga_a_mini_certa_e_desliga_tudo():
    from arl.hal_pico import HalPico
    cfg = inicio.config("torre")
    i2c = I2CFalso()
    hal = HalPico(cfg, i2c=i2c)
    assert all(i2c.regs[(e, r)] == 0 for e in cfg.MCP23017 for r in (0x00, 0x01, 0x14, 0x15))   # tudo saída, em 0
    hal.bomba(2, 1)                           # canal 2 = chip 0x20, porta A, bits 2/3 → IN1 = 1, IN2 = 0 (frente)
    assert i2c.regs[(0x20, 0x14)] == 0b0000_0100
    hal.bomba(2, -1)                          # ré: IN1 = 0, IN2 = 1
    assert i2c.regs[(0x20, 0x14)] == 0b0000_1000
    hal.bomba(6, 1)                           # canal 6 = chip 0x20, porta B, bits 2/3
    assert i2c.regs[(0x20, 0x15)] == 0b0000_0100 and i2c.regs[(0x20, 0x14)] == 0b0000_1000
    hal.bomba(29, 1)                          # canal 29 = chip 0x23, porta B, bits 0/1
    assert i2c.regs[(0x23, 0x15)] == 0b01
    hal.agitador("t", 0.5)
    assert hal.pwm["t"].duty_u16() == 32767
    hal.desligar_tudo()
    assert all(i2c.regs[(e, r)] == 0 for e in cfg.MCP23017 for r in (0x14, 0x15)) and hal.pwm["t"].duty_u16() == 0
    assert hal.vazamento() is True            # pull-up sem laço ligado = aberto (seguro)
    with pytest.raises(OSError):
        hal.massa_g("t")                      # sem cal.json: não inventa massa


@pytest.mark.parametrize("arq", PICO, ids=lambda p: os.path.relpath(p, FIRMWARE))
def test_so_modulos_que_o_micropython_tem(arq):
    if os.path.basename(arq) in SO_PC:
        return
    proibidos = r"^\s*(from|import)\s+(typing|dataclasses|abc|__future__|collections|threading|asyncio|pathlib|zlib|re|struct|enum)\b"
    src = open(arq, encoding="utf-8").read()
    assert not re.search(proibidos, src, re.M), arq
    assert ":=" not in src


MPY = shutil.which("mpy-cross") or os.path.join(os.path.dirname(FIRMWARE), ".venv", "bin", "mpy-cross")


@pytest.mark.skipif(not os.path.exists(MPY), reason="mpy-cross não instalado (pip install mpy-cross no venv)")
@pytest.mark.parametrize("arq", PICO, ids=lambda p: os.path.relpath(p, FIRMWARE))
def test_compila_no_mpy_cross(arq, tmp_path):
    r = subprocess.run([MPY, "-o", str(tmp_path / "x.mpy"), arq], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_ads1220_configura_e_converte():
    import machine
    from arl.drivers.ads1220 import ADS1220, contas_de
    spi = machine.SPI(0, polarity=0, phase=1)
    adc = ADS1220(spi, machine.Pin(17, machine.Pin.OUT, value=1), machine.Pin(20, machine.Pin.IN), 3.3)
    assert spi.escritas[0] == b"\x06"                       # RESET
    assert spi.escritas[1] == bytes([0x40 | (1 << 2) | 2, 0x00, 0xC0, 0x00])   # reg 1–3: 20 SPS, VREF = AVDD
    spi.resposta = bytes([0x40, 0x00, 0x00])                # 2^22 contas = metade da escala positiva
    assert abs(adc.ler_V(1) - 1.65) < 1e-9
    assert spi.escritas[-2] == bytes([0x40, 0x91, 0x08])    # MUX AIN1–AVSS, PGA desligado, START
    assert contas_de(b"\xff\xff\xff") == -1 and contas_de(b"\x80\x00\x00") == -(1 << 23)


def test_hal_pico_do_fluorimetro_segue_o_c6():
    from arl.hal_pico import HalPico
    cfg = inicio.config("fluorimetro")
    assert {v[0] for v in cfg.CANAIS.values()} == {"descarte", "amostra", "OPA", "padrão de amônio", "RO"}
    pinos = [p for par in cfg.PINOS_MINI.values() for p in par] + list(cfg.PINO_LED.values()) + \
        [cfg.PINO_SCK, cfg.PINO_MOSI, cfg.PINO_MISO, cfg.PINO_CS, cfg.PINO_DRDY]
    assert len(pinos) == len(set(pinos)) and all(0 <= p <= 28 for p in pinos)   # GPIO do RP2040, sem repetir
    hal = HalPico(cfg, i2c=I2CFalso())
    hal.bomba(3, 1)
    assert [p.value() for p in hal.p_mini[3]] == [1, 0]
    hal.led_fluor("uv", True)
    hal.led_fluor("azul", True)                              # acender um apaga o outro
    assert hal.p_led["uv"].value() == 0 and hal.p_led["azul"].value() == 1
    assert hal.opt101_V(0) == 0.0                            # SPI falso responde 0 contas
    hal.desligar_tudo()
    assert all(p.value() == 0 for par in hal.p_mini.values() for p in par) and hal.p_led["azul"].value() == 0
