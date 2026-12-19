"""Six-mode product pencil and rational certificate of a positive real collision."""

import json
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..campaign15 import ARCHIVE
from ..fifteen.fox import inverse
from ..fourteen.fox import clock_rows, determinant, kernel, rank, x
from ..nine.matrix import build


def hessian(t, v):
    a = [[0] * 6 for i in range(6)]
    for (i, j), w in zip(t, v, strict=True):
        a[i - 1][j - 1] = a[j - 1][i - 1] = (1 + int(i == j)) * w
    return a


def cubic(t, ks):
    positions = list(combinations_with_replacement(combinations(range(6), 3), 2))
    rows = []
    for abc in combinations_with_replacement(range(3), 3):
        h = hessian(t, [sum(ks[i][j] for i in abc) for j in range(21)])
        rows.append([determinant([[h[i][j] for j in b] for i in a]) for a, b in positions])
    piv = []
    for i, c in enumerate(zip(*rows)):
        if rank([*piv, c]) > len(piv):
            piv.append(c)
            if len(piv) == 10:
                break
    if len(piv) != 10:
        raise ArithmeticError("minors")
    return piv


def equations(y, t, rows):
    forms = []
    for i, j in t:
        grad = [Q(0)] * 24
        v = 0
        for sign, p in [(1, 0), (-1, 12)]:
            for m, n in [(i, j), (j, i)] if i != j else [(i, j)]:
                h = p + m - 1
                k = p + n + 5
                v += sign * y[h] * y[k]
                grad[h] += sign * y[k]
                grad[k] += sign * y[h]
        forms.append([v] + grad)
    data = [x.evaluate(u, list(zip(*forms))) for u in rows]
    return [r[0] for r in data], [list(r[1:]) for r in data]


def positive(t, rows):
    # Continue the XV solution into the four positive sixth coordinates.
    R = []
    for v in rows:
        if rank(R + [v]) > len(R):
            R.append(v)
    seed = list(map(Q, json.loads((ARCHIVE / "fox.json").read_text())["centre"]))
    y = [v for j in range(4) for v in seed[j * 5 : j * 5 + 5] + [Q(1, 10**7)]]
    _, base = equations([Q(0) if i % 6 == 5 else v for i, v in enumerate(y)], t, R)
    cols, _ = inverse(base, [i for i in range(24) if i % 6 != 5] + [5, 11])
    return certify(y, t, R, cols)


def certify(y, t, R, cols):
    for _ in range(5):
        val, jac = equations(y, t, R)
        cols, inv = inverse(jac, cols)
        for i, v in zip(cols, x.evaluate(val, inv)):
            y[i] = round(y[i] - v, 38)
    val, jac = equations(y, t, R)
    cols, inv = inverse(jac, cols)
    for i, row in enumerate(inv):
        if [sum(a * b[k] for a, b in zip(row, jac)) for k in cols] != [
            int(i == j) for j in range(len(cols))
        ]:
            raise ArithmeticError("inverse")
    beta = max(map(abs, x.evaluate(val, inv)))
    norm = max(sum(map(abs, r)) for r in inv)
    L = 4 * max(sum(map(abs, r)) for r in R)
    rad = Q(1, 10**18)
    gap = (y[12] - rad) * (y[18] - rad) - (y[0] + rad) * (y[6] + rad)
    if not (min(y) > rad and gap > 0 and beta + norm * L * rad**2 < rad and 2 * norm * L * rad < 1):
        raise ArithmeticError(float(min(y)), float(gap), float(beta), float(norm))
    return dict(
        centre=list(map(str, y)),
        columns=cols,
        L=L,
        radius=str(rad),
        bounds=[float(beta), float(norm), float(gap), float(min(y))],
    )


def run(times, inputs):
    t, r, rows, ranks = clock_rows(6)
    k = [kernel(rows[: n * len(r)]) for n in (2, 3, 4)]
    if not all(not any(x.evaluate(range(1, 7), hessian(t, v))) for v in k[1]):
        raise ArithmeticError("gradient")
    co = [sum(a * 1000003**j for j, a in enumerate(col)) % (1 << 64) for col in zip(*rows[:16])]
    with TemporaryDirectory() as d:
        pairs, distinct = map(
            int,
            check_output(
                [build(d, "fox", Path(__file__).parent)], input=" ".join(map(str, co)), text=True
            ).split(),
        )
    independent = []
    for row in rows[:16]:
        if rank(independent + [row]) > len(independent):
            independent.append(row)
    if len(independent) != 13:
        raise ArithmeticError("pencil")
    with TemporaryDirectory() as d:
        height, pencils = map(
            int,
            check_output(
                [build(d, "pencil", Path(__file__).parent)],
                input="".join(" ".join(map(str, row)) + "\n" for row in independent),
                text=True,
            ).split(),
        )
    if pencils != height * (height - 1) // 2:
        raise ArithmeticError((height, pencils))
    return dict(
        fixed_factors=height,
        pencils=pencils,
        radicals=r,
        ranks=ranks,
        kernels=k,
        cubics=cubic(t, k[1]),
        positive=positive(t, rows[:16]),
        pairs=pairs,
        distinct=distinct,
    )
