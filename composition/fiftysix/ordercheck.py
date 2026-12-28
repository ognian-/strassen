"""Verify the quartic and eight sextic calibration pairs at their marked closing step."""

import json
from fractions import Fraction as Q
from functools import cache
from pathlib import Path

from ..fiftyfive._moments import cycle
from .signpaths import ledger


@cache
def data(w):
    v = [complex(*q) for q in ledger(w)[0]]
    n = len(v)
    e = [int(z.real**2 + z.imag**2) for z in v]
    corr = lambda x: [
        sum(a * b for a, b in zip(x, x[j:] + x[:j], strict=True)) for j in range(len(x))
    ]
    h = corr(e)
    P = cycle(v)
    assert sum(e) == 4 * P[2][0][0]
    b = sum(x * x * y.conjugate() for x, y in zip(v, v[1:] + v[:1], strict=True))
    B = int(b.real**2 + b.imag**2)
    q = Q(7 * h[0], 64)
    for t in (2, 4):
        q += Q(sum(h[j % n] * t ** (n - j) for j in range(1, n + 1)), 4 * (t**n - 1))
    assert q == Q(str(P[4][0][0]))
    return h, B, [q, Q(str(P[6][0][0]))]


def run(times, inputs):
    panel = json.loads(
        (
            Path(__file__).resolve().parents[2] / "artifacts/campaign55/pressure.json"
        ).read_text()
    )
    out = []
    for row in [*panel["controls"][:3:2], *panel["holonomy"]]:
        u, v = row["words"]
        h, b, q = data(u)
        j, c, p = data(v)
        k = 0 if q[0] != p[0] else 1
        if k:
            assert h == j and b == c and q[1] != p[1]
        assert q[k] - p[k] == Q(row["log_difference_angular_mean"][2 * k])
        out.append([u, v, 4 + 2 * k, str(q[k] - p[k]), b - c])
    return {"old": out}
