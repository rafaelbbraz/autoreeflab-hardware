# drv8833.py — ponte H dupla (TI DRV8833, datasheet SLVSAR1, tabela "H-Bridge Logic"): por motor, IN1/IN2:
#   0/0 solta (coast) · 1/0 frente · 0/1 ré · 1/1 freio (brake). Aqui os IN vêm de 2 bits de um MCP23017.
# nSLEEP fica em alto no módulo (pull-up da placa), ESTIMADO: conferir no módulo comprado.
FRENTE, RE, SOLTA, FREIO = 1, -1, 0, 2
_NIVEIS = {FRENTE: (1, 0), RE: (0, 1), SOLTA: (0, 0), FREIO: (1, 1)}


def mini(mcp, porta, b1, b2, sentido):
    n1, n2 = _NIVEIS[sentido]
    mcp.bits(porta, {b1: n1, b2: n2})
