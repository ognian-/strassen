"""Coxeter galleries at a fixed metric tolerance, retaining or dropping purchases."""

import argparse
import json
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from ..fiftynine.gocstep import (
    E,
    F,
    I,
    J,
    basis,
    chart,
    gallery,
    inv,
    mm,
    neg,
    purchase,
    response,
    solve,
    steps,
)

UNIT = [tuple(int(i == j) for i in range(16)) for j in range(16)]
EPS = Q(1, 1000)


def pack(a):
    if isinstance(a, tuple):
        return list(a)
    d, b = Q(a).as_integer_ratio()
    return [d, 0, b]


def bound(a, m):
    r, s, d = pack(a)
    x = 1618034 if m == 5 else 1732051
    # Lower and upper consecutive rational bounds on the positive root.
    if m == 5:
        assert (x - 1) ** 2 - (x - 1) * 10**6 < 10**12 < x * x - x * 10**6
    else:
        assert (x - 1) ** 2 < 3 * 10**12 < x * x
    return max(abs(10**6 * r + j * s) for j in (x - 1, x)) / (Q(10**6) * d)


def ceilings(rows, m):
    return [int(-(-sum(bound(a, m) for a in v) // 1)) for v in rows]


def retained(m, walk, D):
    # Keep precisely the earlier incremental pivots.
    A = []
    trace = []
    for v, row, _ in steps(walk):
        A.extend(purchase(v, I)[j] for j in row[-1])
        trace.append(len(A))
        if len(A) == 13:
            break
    assert len(A) == 13
    # Trace-free insertions carried by trace(A) times a right form.
    P = [tuple(u * v for u, v in product(I, e)) for e in (E, F, J)]
    B = A + P
    H = solve(B, UNIT + response(D) + response(I))
    numbers = ceilings([r[:13] for r in H], m)
    assert max(numbers[:16]) <= 70 and max(numbers[16:]) <= 54
    for A0, coef in zip(UNIT + response(D) + response(I), H, strict=True):
        assert (
            tuple(
                sum(c * v[j] for c, v in zip(coef, B, strict=True)) for j in range(16)
            )
            == A0
        )
    return [trace, numbers, [[pack(z) for z in v] for v in H]]


def fresh(m, D):
    A = purchase(I, I)
    C = tuple(a + b for a, b in zip(I, D, strict=True))
    B = A + [chart(C, C)[j] for j in (0, 1, 2, 5)]
    T = solve(B, response(D) + response(I))
    cost = ceilings(T, m)
    assert max(cost) <= 100
    _, indices = basis(UNIT, basis(A)[0])
    B = A + [UNIT[j] for j in indices]
    L = solve(B, UNIT + response(D) + response(I))
    n = ceilings(L, m)
    assert max(n[16:]) + max(n[:16]) // 2 + 1 < 100
    return [cost, [[pack(z) for z in t] for t in T], indices, n]


def activations(m):
    # Squared distance to a two-dimensional retained correction.
    rows = []
    for t in [Q(), Q(1, 65536), Q(11, 10000), Q(31, 10000), Q(1, 16)]:
        if m == 6:
            widths = [9 * t * t / (88 + 48 * t + 7 * t * t), 3 * t * t / 28]
        else:
            x = gallery(m)[0][1]
            c2 = x * x * Q(1, 4)
            widths = [(1 - c2) * (2 + x) * Q(1, 4) / (1 + c2) * t * t] * 2
        # Exact decisions with the rational enclosure used only for checking signs.
        decisions = []
        for w in widths:
            r, s, _d = pack(w - EPS**2)
            X = (1618033, 1618034) if m == 5 else (1732050, 1732051)
            assert (r * 10**6 + s * X[0]) * (r * 10**6 + s * X[1]) > 0
            decisions.append(r * 10**6 + s * X[0] > 0)
        rows.append([str(t), *[pack(z) for z in widths], decisions])
    return rows


def panel(m):
    pair = gallery(m)
    x = pair[0][1]
    D = (x, -2, 2, -x)
    walks = []
    for s in (0, 1):
        W = [I]
        for j in range(m):
            W.append(mm(W[-1], pair[(j + s) % 2]))
        walks.append(W)
    U = mm(pair[0], E)
    current = I
    tags = {}
    for i in range(2 * m):
        tags[mm(current, E)] = i
        current = mm(current, U)
    assert current == I and len(tags) == 2 * m
    tests = []
    orbit = set()
    for h in walks[0] + walks[1][1:-1]:
        a = mm(mm(h, D), inv(h))
        b = mm(mm(h, E), inv(h))
        assert a == D or a == neg(D)
        j = tags[b if a == D else neg(b)]
        orbit.add(j)
        tests.append([int(a == D), j])
    assert orbit == set(range(10) if m == 5 else (0, 4, 8))
    return {
        "m": m,
        "orbit": tests,
        "retained": [retained(m, W, D) for W in walks],
        "fresh": fresh(m, D),
        "tolerance": activations(m),
    }


def run():
    return [panel(m) for m in (5, 6)]


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("--out", type=Path, required=True)
    arg.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
