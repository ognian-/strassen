"""The revised checkpoint, all one- and two-backup exchanges, and private columns."""

from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour import _addresses as ad
from ..fiftysix import pivots as pv
from ._donors import details, every, front, private
from .closing import compile_solver
from .twelve import schedules

REQUIRES = ("basisstop",)


def classify(exe, G, W, A, offer, s):
    cap = s[:, 0]
    box, rows = every(G)
    a = abs(rows @ G)
    assert np.array_equal((a == 1).any(axis=0), cap <= 12)
    high = np.flatnonzero(cap > 12)
    high_masks = [(W + offer)[i] for i in high]
    stats = private(G, rows, cap > 12)
    raw, candidates = pv.evaluate(G, s)
    best = min(candidates)
    top = min(candidates, key=lambda u: (u[1], u[0]))
    single = [
        len(candidates),
        best,
        top,
        min((c for c in candidates if c[0] <= 41), key=lambda q: q[1], default=None),
    ]
    pair = front(exe, G, cap)
    checks = []
    for move in [
        [],
        best[-2:],
        top[-2:],
        pair["front"][0][-4:],
        pair["front"][-1][-4:],
    ]:
        if move not in [r["swap"] for r in checks]:
            data = details(G, A, s, move)
            if len(move) == 4:
                assert [*data["service"], *move] in pair["front"]
            checks.append(data)
    hard = W.index(8605)
    return {
        "original": raw,
        "high": high.tolist(),
        "high_masks": high_masks,
        "hard": [hard, G[:, hard].tolist(), s[hard].tolist()],
        "box": box,
        "through_twelve": len(rows),
        "bound": stats,
        "single": single,
        "pair": pair,
        "policies": checks,
    }


def run(times, inputs):
    result = {}
    populations = []
    for name, _end, W, offer in schedules(inputs):
        R, A = ad.inverse(7, W)
        G = np.column_stack([R[offer], -np.eye(6, dtype=int)])
        populations.append([name, G, W, A, offer])
    res, _ = pv.minima([h[1] for h in populations])
    with TemporaryDirectory() as loc:
        exe = compile_solver(loc, "_frontier")
        for (name, *data), s in zip(populations, res, strict=True):
            result[name] = classify(exe, *data, s)
    return result
