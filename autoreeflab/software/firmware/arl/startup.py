# startup.py — assembles an instrument: configuration + HAL + transport + actions → Core.
from arl.core import Core
from arl.actions import ACTIONS


def config(name):
    if name == "tower":
        from arl.tower_config import Tower
        return Tower()
    if name == "probes":
        from arl.probes_config import Probes
        return Probes()
    if name == "fluorometer":
        from arl.fluorometer_config import Fluorometer
        return Fluorometer()
    if name == "power-box":
        from arl.power_box_config import PowerBox
        return PowerBox()
    raise ValueError("unknown instrument: %s" % name)


def assemble(cfg, hal, transport):
    return Core(cfg, hal, transport, ACTIONS[cfg.DEV])
