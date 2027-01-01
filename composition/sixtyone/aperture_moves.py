"""LXI. Calibrated and uncalibrated Gaussian cuts on the same pair of steps."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, product
from math import gcd

from ..sixty.measured import TICKS, phase
from .aperture import (
    ONE,
    angular,
    chambers,
    determinant,
    direct,
    mandatory,
    matching,
    output,
    slope,
    traces,
    unpack,
)

# A length is h/2+i*a+j*b. In each row the order is (p,u,r,s).
SEPARATE = (
    ((-534, 857, 0), (192, -307, 0), (55, -87, 0), (289, -463, 0)),
    ((-140, 0, 335), (-27, 0, 65), (-94, 0, 225), (263, 0, -625)),
)
POOLED = (
    (
        (1039466, -1559198, -158808),
        (-420840, 631263, 64291),
        (-78624, 117934, 12017),
        (-540000, 810001, 82500),
    ),
    (
        (70562, -105840, -10784),
        (323064, -484595, -49358),
        (-20158, 30237, 3082),
        (-373466, 560198, 57060),
    ),
)
TRIANGLE = (
    (0, 1, 0, 2, 1, 1, 1, 0, 2, 1, 1),
    (0, 2, 1, 4, 3, 3, 2, 1, 5, 2, 2),
    (15625, 122835, 39460, 127523, 87551, 125051, 75801, 70869, 154050, 76649, 76617),
)


def obstruction(forms):
    """Integer coefficient in the own angle, all other shifts held fixed."""
    D = [ONE] + [
        tuple(2 * x + 5 * y for x, y in zip(u, v, strict=True))
        for u, v in pairwise(forms[1:])
    ]
    rows = [list(map(Q, z)) for z in D]
    pivots = []
    for i in range(4):
        r = len(pivots)
        p = next((k for k in range(r, 4) if rows[k][i]), None)
        if p is None:
            continue
        row = rows[p]
        base = [h / row[i] for h in row]
        rows[p] = rows[r]
        rows[r] = base
        for k in range(4):
            if k != r and rows[k][i]:
                rows[k] = [
                    v - rows[k][i] * b for v, b in zip(rows[k], base, strict=True)
                ]
        pivots.append(i)
    if any(row[-1] for row in rows[len(pivots) :]):
        return "inconsistent"
    if len(pivots) == 4 and any(z[-1].denominator != 1 for z in rows):
        return "nonintegral"
    q = list(map(Q, forms[1]))
    for i, row in zip(pivots, rows[: len(pivots)], strict=True):
        q = [h - q[i] * v for h, v in zip(q, row, strict=True)]
    assert not any(q)
    return "width in rational span of one"


def bypass():
    return {
        str(side): Counter(
            obstruction(x) for x in sorted({forms for forms, vs in chambers(3, side)})
        )
        for side in (-1, 1)
    }


def corners():
    return [
        (x + phase(17)[0], y + phase(37)[0]) for x, y in product(range(2), repeat=2)
    ]


def steps(x, y, i):
    return (x, y)[i]


def data(rows, x, y):
    return tuple(
        tuple(h * (TICKS // 2) + a * x + b * y for h, a, b in R) + (steps(x, y, i),)
        for i, R in enumerate(rows)
    )


def cut_order(v, m):
    """All dated endpoints sorted by their lifted values reduced modulo the turn."""
    p, u, r, s, a = v
    n = p + u + r + s
    cuts = sorted(
        ((b - j * a) % n, (b - j * a) // n, i, j)
        for i, b in enumerate((0, p, p + r, n - s))
        for j in range(m + 1)
    )
    return [
        (q, i, j, k > 0 and t == cuts[k - 1][0]) for k, (t, q, i, j) in enumerate(cuts)
    ]


def comparison(rows, m):
    output = []
    order = []
    for a, b in corners():
        A, B = data(rows, a, b)
        assert all(
            sum(v[:4]) == TICKS and v[0] >= v[1] > 0 and v[2] >= v[3] > 0
            for v in (A, B)
        )
        l, r = direct(A, m + 1), direct(B, m + 1)
        assert traces(l)[:m] == traces(r)[:m]
        assert traces(l)[m] != traces(r)[m] and l[1] != r[1]
        output.append(
            {
                "angles": (a, b),
                "parameters": (A, B),
                "profiles": (l, r),
                "readings": (traces(l), traces(r)),
            }
        )
        order.append((cut_order(A, m + 1), cut_order(B, m + 1)))
    assert all(p == order[0] for p in order)
    prices = []
    for p, u, r, s in rows:
        positions = [p, tuple(x + y for x, y in zip(p, r, strict=True)), s]
        prices.append([abs(i) + abs(j) for h, i, j in positions])
    return {
        "terms": rows,
        "anchored_shift_counts": prices,
        "tick_denominator": TICKS,
        "box_corners": output,
    }


def coefficients(t):
    x, y, z = map(angular, t)
    unit = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    return tuple(
        tuple(determinant(*triple) for triple in [(e, y, z), (x, e, z), (x, y, e)])
        for e in unit
    )


def inclusion(triple, x, y):
    a, b, c = map(angular, triple)
    d = determinant(a, b, c)
    assert d
    z = (TICKS, x, y)
    return all(
        k * d > 0
        for k in (determinant(z, b, c), determinant(a, z, c), determinant(a, b, z))
    )


def classify():
    # Keep both assignments of the folded steps and all triangle orientations.
    box = corners()
    signed = Counter()
    witness = []
    for i, j, block in matching(mandatory(6, -1), mandatory(6, 1)):
        if not slope(block):
            continue
        for tri in combinations(block, 3):
            if not determinant(*map(angular, tri)):
                continue
            if max(z[0] for z in tri) == 0:
                continue
            for rev in (False, True):
                ok = [inclusion(tri, *((y, x) if rev else (x, y))) for x, y in box]
                if not any(ok):
                    # One common separating constraint must hold on the entire box.
                    d = determinant(*map(angular, tri))
                    cols = coefficients(tri)
                    assert any(
                        all(
                            (u * TICKS + v * (y if rev else x) + w * (x if rev else y))
                            * d
                            < 0
                            for x, y in box
                        )
                        for u, v, w in zip(*cols, strict=True)
                    )
                else:
                    assert all(ok)
                    witness.append((rev, i, j, tuple(sorted(block))))
                signed["admitted" if ok[0] else "excluded"] += 1
    assert witness == [(False, 16, 14, TRIANGLE)]
    return dict(signed)


def calibration():
    coeff = coefficients(TRIANGLE)
    coords = tuple(map(angular, TRIANGLE))
    den = determinant(*coords)
    assert den == 25967 and gcd(den, 15625) == 1
    rays = [x for x in TRIANGLE]
    gap = slope(rays)
    assert gap == (Q(-15625, den), Q(31250, den), Q(31250, den))
    out = []
    for a, b in corners():
        lambdas = [u * TICKS + v * a + w * b for u, v, w in zip(*coeff, strict=True)]
        assert min(lambdas) > 0
        z = tuple(
            sum(h * x for h, x in zip(lambdas, col, strict=True))
            for col in zip(*rays, strict=True)
        )
        assert angular(z) == (TICKS * den, a * den, b * den)
        left, right = [direct(v, 7) for v in unpack(z)]
        assert (
            traces(left)[:6] == traces(right)[:6]
            and traces(left)[-1] != traces(right)[-1]
        )
        assert right[1] - left[1] == 15625 * (2 * (a + b) - TICKS) > 0
        out.append(
            {
                "angles": (a, b),
                "combination": lambdas,
                "row": z,
                "avoidance": (left, right),
            }
        )
    # A primitive half offset plus ordinary moves generate the whole table.
    for h in range(2):
        for j in (0, 1, 2, 3):
            choices = [unpack(z)[h][j] for z in TRIANGLE]
            u, v, w = (
                sum(b * c for b, c in zip(line, choices, strict=True)) for line in coeff
            )
            assert (2 * u + v) % den == (2 * u + w) % den == 0
    return {
        "rays": TRIANGLE,
        "matrix": coords,
        "inverse_columns": coeff,
        "box_denominator": den * TICKS,
        "corners": out,
    }


def run():
    return {
        "three_forms": bypass(),
        "separate": comparison(SEPARATE, 2),
        "pooled": comparison(POOLED, 5),
        "calibrated": calibration(),
        "choices": classify(),
    }


if __name__ == "__main__":
    output(run)
