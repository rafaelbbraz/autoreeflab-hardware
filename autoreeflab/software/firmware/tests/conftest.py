"""Firmware tests on the PC: CPython + shims (utime, machine, network) + fake HAL. Every message the firmware sends is
checked against the contract schema and CRC by contract/validate.py itself."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
FIRMWARE = os.path.dirname(HERE)
SOFTWARE = os.path.dirname(FIRMWARE)
sys.path[:0] = [os.path.join(FIRMWARE, "shims"), FIRMWARE, os.path.join(SOFTWARE, "contract")]

import utime  # noqa: E402
import validate  # noqa: E402  (contract/validate.py)
from arl import startup  # noqa: E402
from arl.hal_fake import HalFake  # noqa: E402
from arl.transport import MemoryTransport  # noqa: E402


def check(line):
    """firmware line → dict; fails the test if it does not pass the contract (schema + CRC)"""
    m = json.loads(line)
    e = validate.errors("message", m)
    assert not e, (e, line)
    return m


class Controller:
    """plays the command sender (the protocol executor) on the in-memory transport"""

    def __init__(self, core, tr, dev):
        self.n, self.tr, self.dev = core, tr, dev
        self.seq, self.ncmd = 0, 0

    def line(self, mtype, v=None, **fields):
        self.seq += 1
        m = validate.sign({"v": v or validate.VERSION, "dev": self.dev, "seq": self.seq, "type": mtype, **fields})
        return json.dumps(m, separators=(",", ":"), ensure_ascii=False)

    def new_id(self):
        self.ncmd += 1
        return "c-test-%04d" % self.ncmd

    def feed_cmd(self, action, args=None, cid=None):
        cid = cid or self.new_id()
        body = {"id": cid, "action": action}
        if args is not None:
            body["args"] = args
        self.tr.feed(self.line("cmd", **body))
        return cid

    def cmd(self, action, args=None, cid=None):
        """sends a command, runs the firmware until it answers; returns the new messages (already checked)"""
        n0 = len(self.tr.outputs)
        self.feed_cmd(action, args, cid)
        self.n.step()
        return [check(x) for x in self.tr.outputs[n0:]]

    def outputs(self, since=0):
        return [check(x) for x in self.tr.outputs[since:]]

    def at_ms(self, ms, f):
        """runs f() once, when the fake clock has moved ms from now"""
        state = {"n": 0, "done": False}

        def hook():
            state["n"] += 1
            if not state["done"] and state["n"] >= ms:
                state["done"] = True
                f()
        utime.on_advance(hook)


@pytest.fixture(autouse=True)
def fake_clock():
    utime.use_fake()
    yield
    utime.use_real()


@pytest.fixture
def assemble():
    """assemble('tower', **config_overrides) → (core, hal, controller). Already connected (hello/cap/restart in the output)."""
    def _a(instrument="tower", flow=None, connect=True, **cfg):
        c = startup.config(instrument)
        for k, v in cfg.items():
            setattr(c, k, v)
        hal = HalFake(c, flow=flow)
        tr = MemoryTransport()
        n = startup.assemble(c, hal, tr)
        ctl = Controller(n, tr, c.DEV)
        if connect:
            tr.connect()
            n.step()
        return n, hal, ctl
    return _a


def reply_of(msgs):
    return next(m for m in msgs if m["type"] in ("ack", "err"))
