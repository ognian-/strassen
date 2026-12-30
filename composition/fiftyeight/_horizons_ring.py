"""Matched products beyond triple powers and primitive projection with two extra labels."""

import json
from decimal import Decimal as D
from decimal import localcontext
from fractions import Fraction
from itertools import combinations
from math import lcm

import numpy as np
from sympy import Matrix

from ..fiftyfive._moments import cycle
from ..fiftyfive.ulamrank import diagrams
from ..fiftyseven import armlimits as lim
from ..fiftyseven import doublepower as dp
from ..fiftyseven import horizons_geometry as old
from ..fiftyseven.reflection import power, rings
from ..lv_pilot.periodic import pressure


def polar():
    # Pick the first two reversal pairs of balanced necklaces at the first viable common length.
    for n in (10, 12, 14):
        rows = []
        for a in dp.necklaces(n):
            b = dp.inverse(a, n)
            if a >= b:
                continue
            u, v = dp.text(a, n), dp.text(b, n)
            assert not sum(u) and not sum(v) and u[-1] == v[-1] == -1
            X, Y = (pressure(rings(w)) for w in (u, v))
            assert X == Y
            x = y = (1,) * n
            for i in range(n):
                x, y = [
                    tuple(s[j] * w[j - i] for j in range(n))
                    for s, w in ((x, u), (y, v))
                ]
                assert power(x) == power(y)
            p, q = (cycle(w, 12) for w in (u, v))

            def mean(x):
                return Fraction(str(x.get(0, (0, 0))[0]))

            z = [mean(c) - mean(d) for c, d in zip(p, q, strict=True)]
            assert not any(z[:10]) and not z[11]
            if z[10]:
                rows.append([a, b, z[10], z[12], sum(X)])
                if len(rows) == 2:
                    A, B = rows
                    h = -A[2] / B[2]
                    left = h.denominator
                    right = h.numerator
                    delta = A[3] * left + B[3] * right
                    assert delta
                    return {
                        "n": n,
                        "rows": [[a, b, str(c), str(d), e] for a, b, c, d, e in rows],
                        "counts": [left, right],
                        "twelfth": str(delta),
                    }
    raise AssertionError


def moving():
    out = {}
    with localcontext() as ctx:
        ctx.prec = 125
        for key, z in [("plane", D(1)), ("address", lim.tw.alternating())]:
            a = lim.tw.base(z)[0]
            best = lim.asym(z, D(".5"), D(".25"))
            samples = []
            for b, m, d in [(2, 3, 1), (4, 6, 0), (6, 9, 1)]:
                x, y = lim.arms(b, 0)
                assert power(x) == power(y)
                u, v = (
                    "".join(str(3 + t) for t in lim.stretch(q, m, d)) for q in (x, y)
                )
                w = 4 * m + 2 * d + 2
                value = lim.price(z, u, v, w)
                target = lim.asym(z, D(".5"), D(".25") - D(7) / (16 * b))
                assert ((-1) ** (d + 1)) * value > 0
                samples.append(
                    [
                        b,
                        m,
                        d,
                        w,
                        lim.fmt(value),
                        lim.fmt(value * (w - 1) / (w * a)),
                        lim.fmt(abs(value) / target),
                    ]
                )
            out[key] = [lim.fmt(best), lim.fmt(best / a), samples]
    return out


def basis(n):
    rows = tuple(combinations(range(2 * n), n))
    masks = [sum(1 << j for j in q) for q in rows]
    selected = {k: i for i, k in enumerate(masks) if k & 1}
    K = np.zeros((len(selected), len(diagrams(n))), dtype=np.int64)
    for i, diagram in enumerate(diagrams(n)):
        for mask, j in selected.items():
            if all((mask >> x ^ mask >> y) & 1 for x, y in diagram):
                K[j, i] = (-1) ** sum((mask >> y) & 1 for x, y in diagram)
    return list(selected), K


def lift():
    I, B = basis(3)
    J, C = basis(4)
    T = np.kron(np.eye(len(I), dtype=np.int64), np.array([[1, -1]]))
    inj = np.zeros((len(J), len(I)), dtype=np.int64)
    for j, k in enumerate(I):
        inj[J.index(k | 64), j] = 1
        inj[J.index(k | 128), j] = -1
    assert np.array_equal(inj.T @ inj, T @ T.T)
    for K in (B, C):
        piv = Matrix(K.T).rref()[1]
        assert abs(Matrix(K[list(piv)]).det()) == 1
    rows = []
    for mask, *rest in json.loads((old.BASE / "horizons.json").read_text())[
        "primitive"
    ]["orbits"]:
        W = old.kernel(mask)
        if not W:
            continue
        X = Matrix(np.array(W) @ inj.T)
        G = X * X.T
        Y = G.inv() * X
        ambient = lcm(*(int(z.q) for z in Y))
        price = lcm(*(int(z.q) for z in Y * Matrix(C)))
        row = [mask, len(W), int(G.det()), ambient, price]
        if mask in [127, 223]:
            # One integral primitive input attaining the exact denominator.
            charge = Y * Matrix(C)
            for d in (1, 2, 3):
                pick = next(
                    (
                        T
                        for T in combinations(range(C.shape[1]), d)
                        if lcm(*(int(z.q) for z in charge[:, T] * Matrix.ones(d, 1)))
                        == price
                    ),
                    None,
                )
                if pick:
                    break
            assert pick
            y = price * X.T * charge[:, pick] * Matrix.ones(d, 1)
            assert all(int(z) == z for z in y)
            row.extend(
                [
                    list(pick),
                    [int(t) for t in y],
                    max(map(abs, map(int, y))),
                    sum(map(abs, map(int, y))),
                    70 + int(np.abs(C[:, pick].sum(1)).sum()),
                ]
            )
        rows.append(row)
    # Search deterministic bases for a genuinely nonsaturated 14-read panel.
    rng = np.random.default_rng(58004)
    from ._horizons_freq import rref

    for _ in range(500):
        perm = rng.permutation(len(J))
        Q = C[perm]
        _, p = rref(Q.T)
        R = Q[p]
        if len(rref(R, 2)[1]) < 14:
            det = int(Matrix(R).det())
            assert det and det % 2 == 0
            return {
                "orbits": rows,
                "damage": [perm[p].tolist(), det, len(rref(R, 2)[1])],
            }
    return {"orbits": rows, "damage": None}


def irregular():
    # Nonalternating widths and actual interlaced clock.
    from ..fiftyseven.reflection import deck

    b = 4
    x, y = lim.arms(b, 0)
    n = len(x)
    out = []
    with localcontext() as ctx:
        ctx.prec = 125
        for extras in [(0, 0, 1, 1), (0, 0, 0, 2)]:
            W = extras * (n // 4)
            charge = [0] * 5
            for sign, f in [(1, x), (-1, y)]:
                I = [int(t != f[i - 1]) for i, t in enumerate(f)]
                for i in range(n):
                    if I[i - 2] and I[i - 1] and I[i]:
                        charge[W[i - 2] + W[i - 1]] += sign
            assert sum(map(abs, charge)) <= n // 4
            for m in (4, 9):

                def expand(f, m=m, W=W):
                    seq = tuple(
                        t for t, d in zip(f, W, strict=True) for _ in range(m + d)
                    )
                    return tuple(t * (-1) ** i for i, t in enumerate(seq))

                a, bw = expand(x), expand(y)
                w = 4 * m + 2
                assert not sum(a) and not sum(bw) and power(a) == power(bw)
                assert deck(rings(a), w) == deck(rings(bw), w)
                vals = []
                for z in (D(1), lim.tw.alternating()):
                    alpha = lim.tw.base(z)[0]
                    theta = -(alpha**-2)
                    q = sum(t * theta**j for j, t in enumerate(charge)) / n
                    prediction = -lim.asym(z, D(".5"), q)
                    u, v = ("".join(str(3 + t) for t in s) for s in (a, bw))
                    value = lim.price(z, u, v, w)
                    vals.append([lim.fmt(prediction), lim.fmt(value)])
                out.append([extras, m, charge, vals])
    return out
