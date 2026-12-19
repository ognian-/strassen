"""Rejoin the two open strata and test nested projections on all remaining masks."""

from pathlib import Path
import json
from ..campaign12 import ARCHIVE as XII
from ..campaign17 import ARCHIVE as XVII
from ..seventeen.matrix import residual, survey
from ..twelve.matrix import variants

HERE = Path(__file__).parent


def population(times, inputs):
    panel = json.loads((XVII / "matrix.json").read_text())
    old = residual()
    base = json.loads((XII / "matrix.json").read_text())
    sample = json.loads((XII / "strata.json").read_text())
    raw = survey("population", [(k, ()) for k, h in variants()], times, 6, HERE)
    out = {}
    for k, r in raw.items():
        low = set(map(int, r))
        if len(low) != sum(v[0] for t, v in base[k]["bins"]["8"].items() if t != "-1"):
            raise ArithmeticError("XII")
        high = set(old[k]) - set(panel[k]["excluded"])
        out[k] = dict(low=sorted(low - set(sample[k]["sample"]["8"])), high=sorted(high))
    if [sum(len(r[t]) for r in out.values()) for t in ("low", "high")] != [23018, 1164]:
        raise ArithmeticError("join")
    return out


def run(times, inputs):
    panel = json.loads((inputs / "population.json").read_text())
    jobs = []
    for group in ("high", "low"):
        scopes = [
            (k, d[group][i : i + 32]) for k, d in panel.items() for i in range(0, len(d[group]), 32)
        ]
        jobs.extend(scopes)
    rows = survey("matrix", jobs, times, 12, HERE)
    out = {}
    for k, data in rows.items():
        bymask = {int(t.split()[0]): list(map(int, t.split()[1:])) for t in data}
        out[k] = {}
        for tag, r in (("low", 8), ("high", 9)):
            result = [[i, *bymask.pop(i)] for i in panel[k][tag]]
            if any(v[1] != r for v in result):
                raise ArithmeticError("rank")
            out[k][tag] = result
        if bymask:
            raise ArithmeticError("coverage")
    return out


def internal(times, inputs):
    panel = json.loads((inputs / "population.json").read_text())
    rows = survey("internal", [(k, d["high"]) for k, d in panel.items()], times, 4, HERE)
    return {k: [list(map(int, t.split())) for t in data] for k, data in rows.items()}
