"""Prices by pole ceiling for independent scalar, leading, prefix and packet comparisons."""

from ..fortyseven.common import get
from ._clockbook import pay
from ._principal import SENSORS


def solve(r):
    family = [v[0] for v in r["minimal"]]
    table = []
    for mode in ("leading", "scalar", "separate", "prefix", "whole"):
        for d in (1, 3):
            vals = [pay(family, cap, mode, d) for cap in range(7)]
            table.append([mode, d, vals])
    tariffs = []
    for d in (1, 3):
        for cap in (1, 2):
            for fee in (1, 2, 3, 4, 7, 10):
                tariffs.append([d, cap, fee, pay(family, cap, "prefix", d, fee)])
    return {"size": r["size"], "curves": table, "tariffs": tariffs}


def run(times, inputs):
    w = get("principal", inputs)
    assert list(map(tuple, w["sensors"])) == list(SENSORS)
    return {"rows": [solve(r) for r in w["rows"]]}
