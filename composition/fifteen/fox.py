"""Certify a positive real product collision using a rational contraction bound."""

import json
from fractions import Fraction as Q

from ..campaign14 import ARCHIVE
from ..fourteen import fox as prev

# Approximate numerical seed. The proof uses only exact rational arithmetic.
SEED = [
    Q(s)
    for s in """
  6.761911232836213 0.01317077217517788  0.9391410916295821   306.9573383278655   8.535667590130188 0.02055781526063745  0.3585440830657837  0.3153630894321605   49.13316122935785   3.387391502993714   1.580605318894954  0.5184540687170022  0.8392806601857448    115.701762365538   3.227859933973286   1.127601702030174  0.4189941329020659  0.2649069132315777   130.3548381313763   8.957528659427757 0.07383918703352271    2.89149388208509 -0.5001100771108599
""".split()
]


def equations(t, ks):
    values = []
    jacobian = []
    for i, (a, b) in enumerate((a, b) for a in range(5) for b in range(a, 5)):
        grad = [Q(0)] * 23
        val = -ks[3][i]
        for j in range(3):
            val -= t[20 + j] * ks[j][i]
            grad[20 + j] = -ks[j][i]
        for base, sign in ((0, 1), (10, -1)):
            for h, k in [(a, b)] if a == b else [(a, b), (b, a)]:
                left = base + h
                r = base + 5 + k
                val += sign * t[left] * t[r]
                grad[left] += sign * t[r]
                grad[r] += sign * t[left]
        values.append(val)
        jacobian.append(grad)
    return values, jacobian


def inverse(jacobian, free=None):
    n = len(jacobian)
    cols = list(range(len(jacobian[0]))) if free is None else free
    a = [[r[i] for i in cols] + [int(j == h) for j in range(n)] for h, r in enumerate(jacobian)]
    piv = []
    for i in range(len(cols)):
        k = len(piv)
        h = max(range(k, n), key=lambda j: abs(a[j][i]))
        if not a[h][i]:
            continue
        piv.append(cols[i])
        a[h], a[k] = a[k], a[h]
        a[k] = [Q(v, a[k][i]) for v in a[k]]
        for j in range(n):
            if j != k:
                a[j] = [v - a[j][i] * z for v, z in zip(a[j], a[k])]
        if len(piv) == n:
            break
    if len(piv) != n:
        raise ArithmeticError("singular")
    return piv, [row[-n:] for row in a]


def certify(t, ks, radius):
    f, j = equations(t, ks)
    free, inv = inverse(j)
    eye = [[sum(a * b[i] for a, b in zip(row, j)) for i in free] for row in inv]
    if any(v != int(i == k) for i, row in enumerate(eye) for k, v in enumerate(row)):
        raise ArithmeticError("inverse")
    beta = max(map(abs, prev.x.evaluate(f, inv)))
    norm = max(sum(map(abs, r)) for r in inv)
    if not (
        min(t[:20]) > radius and beta + 4 * norm * radius**2 < radius and 8 * norm * radius < 1
    ):
        raise ArithmeticError("box")
    return dict(
        free=free,
        residual=str(beta),
        norm=str(norm),
        radius=str(radius),
        minimum=str(min(t[:20])),
        bounds=[float(beta), float(norm), float(8 * norm * radius)],
    )


def run(times, inputs):
    panel = json.loads((ARCHIVE / "fox.json").read_text())
    types, radicals, rows, ranks = prev.clock_rows(5)
    ks = prev.kernel(rows[:14])
    if ks != panel["two"]:
        raise ArithmeticError("basis")
    t = SEED.copy()
    for _ in range(2):
        f, j = equations(t, ks)
        free, inv = inverse(j)
        for i, x in zip(free, prev.x.evaluate(f, inv)):
            t[i] = round(t[i] - x, 24)
    box = certify(t, ks, Q(1, 10**11))
    v = [-2, 0, 1, -20, 0, 0, 0]
    extra = prev.x.evaluate(v, list(zip(*rows[14:21])))
    if list(prev.x.evaluate(extra, ks)) != [0, 0, 0, 36]:
        raise ArithmeticError("observable")
    return dict(
        centre=list(map(str, t)), box=box, radicals=radicals, observable=v, extra=extra, ranks=ranks
    )
