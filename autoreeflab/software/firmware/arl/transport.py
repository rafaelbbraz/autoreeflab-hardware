# transport.py — contract 2.0 JSON lines between whoever gives commands and the instrument Core.
# MemoryTransport: in memory. The standalone executor (executor.py) feeds its `cmd` lines through it, and the unit
# tests play the commander with it.
#
# next() returns ("connected", address), ("line", bytes), ("too_long", None) or None (nothing now).
CONNECTED, LINE, TOO_LONG = "connected", "line", "too_long"


class MemoryTransport:
    """`feed(line)` gives the Core a line; `outputs` keeps what the Core sent."""

    def __init__(self):
        self.queue = []
        self.outputs = []
        self.enabled = True

    def connect(self):
        self.queue.append((CONNECTED, ("memory", 0)))

    def feed(self, line):
        self.queue.append((LINE, line if isinstance(line, bytes) else line.encode("utf-8")))

    def next(self):
        return self.queue.pop(0) if self.queue else None

    def send(self, line):
        if self.enabled:
            self.outputs.append(line)
        return self.enabled
