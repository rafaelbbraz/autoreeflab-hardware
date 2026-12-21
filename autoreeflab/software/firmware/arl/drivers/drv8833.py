# drv8833.py — dual H-bridge (TI DRV8833, datasheet SLVSAR1, "H-Bridge Logic" table): per motor, IN1/IN2:
#   0/0 coast · 1/0 forward · 0/1 reverse · 1/1 brake. Here the INs come from 2 bits of an MCP23017.
# nSLEEP stays high on the module (board pull-up), ESTIMATED: check on the purchased module.
FORWARD, REVERSE, COAST, BRAKE = 1, -1, 0, 2
_LEVELS = {FORWARD: (1, 0), REVERSE: (0, 1), COAST: (0, 0), BRAKE: (1, 1)}


def mini(mcp, port, b1, b2, direction):
    n1, n2 = _LEVELS[direction]
    mcp.bits(port, {b1: n1, b2: n2})
