"""Exact price of an unrestricted weighting. LP proposals, rational primal and dual checks."""

from collections import Counter
from fractions import Fraction as F
from math import lcm

import numpy as np
from scipy.optimize import linprog

from ..fortyseven.common import get
from .splitratio import edges


def price(P, U, V, z):
    n = len(P)
    m = U[0].shape[1]
    R = np.column_stack(
        [
            np.vstack(U),
            -np.repeat(np.eye(n, dtype=int), list(map(len, P)), axis=0),
            -np.concatenate(P),
        ]
    )
    d = np.concatenate([v[:, z] for v in V])
    A = np.zeros((2, m + n + 1), int)
    A[0, :m] = 1
    A[1, m : m + n] = 1
    cost = np.zeros(m + n + 1, dtype=int)
    cost[-1] = 1
    res = linprog(
        cost, R, d, A, [1, 0], bounds=[(0, None)] * m + [(None, None)] * n + [(0, None)]
    )
    assert res.success
    return res.fun, res.x[:m], -res.ineqlin.marginals


def exact(x):
    return F(float(x)).limit_denominator(3000000)


def scaled(p):
    rational = [exact(x) for x in p]
    d = lcm(*(x.denominator for x in rational))
    return [int(x * d) for x in rational]


def pack(w):
    return [[i, int(a)] for i, a in enumerate(w) if a]


def certify(r, P, U, V, z, w):
    den = sum(w)
    assert den > 0 and min(w) >= 0
    return sum(
        int((r.denominator * (a @ w - den * b[:, z]) - r.numerator * den * p).max())
        for a, b, p in zip(U, V, P, strict=True)
    )


def upper(price_vector, r, P, U, V, z):
    # For nontight inequalities a small rational approximation suffices.
    order = price_vector.argsort()
    for den in (100, 10000, 10000000):
        w = np.rint(price_vector * den).astype(int).tolist()
        w[order[-1]] += den - sum(w)
        if certify(r, P, U, V, z, w) <= 0:
            return w
    w = scaled(price_vector)
    assert sum(w) <= 100000000 and certify(r, P, U, V, z, w) == 0
    return w


def lower(r, P, U, V, z, q):
    seq = scaled(q)
    assert min(seq) >= 0 and max(seq) <= 100000000
    Q = np.split(seq, np.cumsum(list(map(len, P)))[:-1])
    N = int(sum(Q[0]))
    assert N > 0 and all(sum(x) == N for x in Q)
    x = sum(t @ a for t, a in zip(Q, U, strict=True))
    y = sum(t @ a for t, a in zip(Q, V, strict=True))
    paid = sum(t @ a for t, a in zip(Q, P, strict=True))
    assert y[z] == y.min() and F(int(x.min() - y.min()), int(paid)) == r
    return {
        "multiplicity": N,
        "groups": [pack(t) for t in Q],
        "from": x.tolist(),
        "to": y.tolist(),
        "writes": int(paid),
    }


def boundary(row):
    c = tuple(map(int, row["corners"]))
    r = F(row["rate"])
    best = None
    items = []
    for x, a, y, P, U, V in edges(c):
        for z in range(len(V[0][0])):
            H = [
                r.denominator * (v - w[:, z, None]) - r.numerator * t[:, None]
                for t, v, w in zip(P, U, V, strict=True)
            ]
            if min(sum(A.max(0) for A in H)) <= 0:
                continue
            val, p, q = price(P, U, V, z)
            key = (x, a, z)
            items.append((key, p, P, U, V))
            if best is None or val > float(best[0]) + 1e-8:
                best = exact(val), key, P, U, V, q
    records = []
    dual = None
    if best is not None and best[0] > r:
        r, (x, a, z), P, U, V, q = best
        dual = {"edge": [x, a, z], **lower(r, P, U, V, z, q)}
    hist = Counter()
    for key, p, P, U, V in items:
        w = upper(p, r, P, U, V, key[-1])
        R = pack(w)
        hist[len(R)] += 1
        records.append([*key, R])
    return {
        "corners": row["corners"],
        "rate": str(r),
        "dual": dual,
        "support": sorted(hist.items()),
        "upper": records,
    }


def run(times, inputs):
    S = get("splitratio", inputs)
    return {"cases": [boundary(row) for row in S["cases"]]}
