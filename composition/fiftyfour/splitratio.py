"""Exact break-even rate for a common addition versus local writes."""

from fractions import Fraction as F
from subprocess import check_output

import numpy as np

from ._prioritysets import build
from ._writecost import costs, junction, placement, terminal
from .splitmixtures import CASES


def edges(c):
    data = costs(c)
    Z = placement(c)
    link = junction(len(c))[1]
    T = [terminal(data, Z, x) for x in range(len(link))]
    for x, L in enumerate(link):
        for a, y in enumerate(L):
            P = [f[x, a] for d, f in data.values()]
            yield x, a, int(y), P, T[x], T[y]


def values(c, x, p):
    return sum(
        v[i] for v, i in zip(terminal(costs(c), placement(c), x), p, strict=True)
    )


def exact(c, exe):
    data = costs(c)
    Z = placement(c)
    payload = [
        " ".join(map(str, [len(data), len(Z), *[d.shape[1] for d, a in data.values()]]))
    ]
    for x, a, y, P, U, V in edges(c):
        row = np.vstack([np.column_stack(group) for group in zip(P, U, V, strict=True)])
        payload.append(f"{x} {a} " + " ".join(map(str, row.ravel().tolist())))
    text = check_output([exe], input="\n".join(payload), text=True)
    *history, summary = [list(map(int, s.split())) for s in text.splitlines()]
    sentinel, trials, work, r, s = summary
    assert sentinel == -1 and trials == junction(len(c))[1].size * len(Z)
    bar = F(0)
    for x, a, z, gain, bill, *p in history:
        y = int(junction(len(c))[1][x, a])
        u = values(c, x, p)
        v = values(c, y, p)
        assert int(u.min() - v[z]) == gain
        assert bill == sum(
            int(B[x, a, i]) for (d, B), i in zip(data.values(), p, strict=True)
        )
        assert F(gain, bill) > bar
        bar = F(gain, bill)
    assert bar == F(r, s)
    assert v[z] == v.min()
    return {
        "corners": "".join(map(str, c)),
        "rate": str(bar),
        "trials": trials,
        "visited": work,
        "history": history,
        "final": [int(u.min()), int(v.min()), y],
    }


def run(times, inputs):
    with build("splitratio") as exe:
        return {"cases": [exact(tuple(map(int, C)), exe) for C in CASES]}
