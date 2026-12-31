"""Surviving scalar products for a perturbed turn. See campaign60_turnprice.md."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import sympy as sp
from mpmath import iv

from ..fiftynine import gocstep as g
from ._turnseeds import SEEDS

GRID = 2**36
OLD = g.purchase(g.I, g.I)
SLOPES = ("0", "18/67", "12/25", "18/25", "56/55", "2")
TILT = sp.Rational(49218, 10**8)


def responses(den):
    """Integer numerators of AB and the six requested turns at t=1/den."""
    r = g.mm(g.S, g.T)
    chambers = (g.I, r, g.mm(r, r), g.S, g.T, g.mm(r, g.S))
    y = tuple(den * a + b for a, b in zip(g.D, g.E, strict=True))
    out = list(g.response(tuple(den * a for a in g.I)))
    for h in chambers:
        out.extend(g.response(g.mm(h, g.mm(y, g.inv(h)))))
    return out


def vec(u, h, f, p, q):
    a, b, c, v = u - h, f + h, f - h, u + h
    return [
        a,
        b,
        (a + p) / 2,
        b,
        (p - a) / 2,
        0,
        -a,
        -b,
        c,
        v,
        0,
        (v + q) / 2,
        -c,
        (q - v) / 2,
        -c,
        -v,
    ]


def frames(k, real, sqrt):
    def row(*args):
        return vec(*map(real, args))

    if k == 0:
        return []
    if k == 1:
        return [[4, 3, 2, 3, -2, 0, -4, -3, 3, 4, 0, 2, -3, -2, -3, -4]]
    if k == 2:
        x, y = sqrt(real(39) / 19), sqrt(real(57) / 13)
        return [row(1, 0, sqrt(real(11) / 19), x, x), row(0, 1, 0, y, -y)]
    if k == 3:
        s = sqrt(real(91))
        return [
            row(1, 0, -13 / s, real(113) / 28, real(113) / 28),
            row(0, 1, 0, real(7) / 4, -real(7) / 4),
            row(1, 0, 5 * s / 78, 0, 0),
        ]
    base = [row(1, 0, 0, 0, 0), row(0, 1, 0, 0, 0)]
    if k == 4:
        return base + [row(0, 0, 0, 1, -1), row(0, 0, 1, -real(1) / 3, -real(1) / 3)]
    assert k == 5
    return base + [row(0, 0, 0, 1, 0), row(0, 0, 0, 0, 1), row(0, 0, 1, 0, 0)]


def slopes(k):
    if not k:
        return ["0"]
    m = sp.Matrix(frames(k, sp.sympify, sp.sqrt))
    start = sp.Matrix(responses(1)) - sp.Matrix(responses(0))
    assert (
        m.rank() == k
        and (start * m.T).is_zero_matrix
        and (sp.Matrix(OLD) * m.T).is_zero_matrix
    )
    slopes = sp.Matrix(responses(0)) * m.T
    z = (slopes * (m * m.T).inv() * slopes.T).diagonal()
    vals = sorted(set(map(sp.simplify, z)))
    assert str(vals[-1]) == SLOPES[k]
    return list(map(str, vals))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def det(a):
    if len(a) == 1:
        return a[0][0]
    return sum(
        (-1) ** i * v * det([b[:i] + b[i + 1 :] for b in a[1:]])
        for i, v in enumerate(a[0])
    )


def left(x, ns):
    return [[dot(x, n[j::4]) for j in range(4)] for n in ns]


def root(word, center):
    """Isolate a real fourth coordinate by exact homogeneous sign tests."""
    ns = [[int(v * 6) for v in m] for m in frames(4, sp.sympify, sp.sqrt)]

    def test(z, d):
        return det(left([v * d for v in word] + [z], ns))

    lo, hi, d = center - 1, center + 1, 10**6
    v = test(lo, d)
    assert v * test(hi, d) < 0
    for _ in range(100):
        z = lo + hi
        d *= 2
        if test(z, d) * v < 0:
            lo, hi = lo * 2, z
        else:
            lo, hi = z, hi * 2
    return iv.mpf([lo, hi]) / d


def product(k, seed, ns):
    if k == 4:
        word, center, pivot, scale = seed
        x = word + [root(word, center)]
        a = left(x, ns)
        a.pop(pivot)
        div = 10**7
    else:
        x, padding, scale = seed
        a = left(x, ns) + padding
        div = 10**6
    assert len(a) == 3
    y = [(-1) ** i * det([b[:i] + b[i + 1 :] for b in a]) for i in range(4)]
    return [p * q * iv.mpf(scale) / div for p in x for q in y]


def quantize(row):
    out = []
    for z in row:
        y = iv.mpf(z) * GRID
        q = round(float(y.mid))
        assert abs(y - q) <= 1
        out.append(q)
    return out


def dyads():
    return [
        ([0, 1, 0, 0], [0, 1, 0, 0]),
        ([0, 0, 1, 0], [0, 0, 1, 0]),
        ([1, -1, -1, 1], [1, 1, 1, 1]),
        ([1, 1, -1, 0], [1, 1, -1, 0]),
        ([0, 1, -1, -1], [0, 1, -1, -1]),
    ]


def tilt():
    # Bound a fixed point displacement from each of the five exact products.
    m = sp.Matrix(frames(5, sp.sympify, sp.sqrt))
    assert max(sum(map(abs, n)) for n in m.tolist()) <= 16
    for x, y in dyads():
        assert (m * sp.Matrix(g.apply(x, y))).is_zero_matrix
        a = [n.reshape(4, 4) for n in (m[i, :] for i in range(5))]
        j = sp.Matrix.vstack(
            *[(n * sp.Matrix(y)).T.row_join(sp.Matrix(x).T * n) for n in a]
        )
        h = j.T * (j * j.T).inv()
        assert j * h == sp.eye(5)
        assert max(sum(map(abs, v)) for v in h.tolist()) <= sp.Rational(5, 2)
    s = sp.Rational(3, 4000)
    assert 16 * s * s + TILT * (1 + s) ** 2 / 2 < sp.Rational(3, 10000)
    m[2, 5] = TILT / 2
    m[3, 10] = -TILT / 2
    assert (m * sp.Matrix(OLD).T).is_zero_matrix
    slopes = sp.Matrix(responses(0))
    start = sp.Matrix(responses(1)) - slopes
    proj = m.T * (m * m.T).inv() * m
    eps = sp.Rational(1, 1000)
    t2 = (1 + TILT**2 / 2) * eps**2 / 2
    for t in (0, sp.sqrt(t2)):
        a = start + t * slopes
        assert all(sp.simplify(z) <= eps**2 for z in (a * proj * a.T).diagonal())
    bound = eps**2 / (
        2 - eps**2 * (1 - (1 - eps) ** 2 * sp.Rational(17, 33)) / (2 * (1 - eps**2 / 4))
    )
    assert t2 < bound and sp.sqrt(bound) - sp.sqrt(t2) < sp.Rational(14, 10**14)
    return {
        "beta": str(TILT),
        "sufficient_squared": str(t2),
        "necessary_squared": str(bound),
    }


def certify(k):
    ns = frames(k, iv.mpf, iv.sqrt)
    if k == 5:
        buys = [g.apply(x, y) for x, y in dyads()]
    else:
        buys = [product(k, s, ns) for s in SEEDS[k]]
    return {**gaincheck(k, ns, buys), "squared_slopes": slopes(k)}


def gaincheck(k, ns, buys):
    d = 16 - k
    m = len(OLD) + len(buys)
    e = 1 if k == 5 else 2
    assert m == d + e
    z = np.array(list(map(quantize, list(OLD) + buys + ns)), dtype=object)
    ident = np.eye(16, dtype=object)
    den = 500 if k else 16
    slope = np.array(responses(0), dtype=object)
    end = np.array(responses(den), dtype=object)
    targets = np.vstack([end - slope, end])
    checked = 0
    worst = 0
    for loss in combinations(range(m), e):
        a = np.delete(z, loss, axis=0)
        # A floating candidate is accepted only after an integer residual test.
        b = (
            np.rint(np.linalg.inv(a.astype(float) / GRID) * GRID)
            .astype(np.int64)
            .astype(object)
        )
        shift = GRID // 40 if k == 5 else 16
        error = abs(ident * GRID**2 - a @ b).sum(1).max() + shift * abs(b).sum(1).max()
        safe = GRID**2 - error
        assert safe > 0
        v = abs(targets @ b)
        raw = (v[:, :d].sum(1) * safe + v.sum(1) * error).max()
        lim = den * GRID * safe
        worst = max(worst, int(raw // lim) + 1)
        assert raw < 100 * lim, (k, loss, worst)
        checked += 1
    return {
        "missed": k,
        "installed": m,
        "losses": e,
        "checked": checked,
        "gain_below": worst,
        "gain_until": f"1/{den}",
    }


def run():
    old = iv.dps
    try:
        iv.dps = 55
        return {"tilt": tilt(), "panels": [certify(k) for k in range(6)]}
    finally:
        iv.dps = old


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
