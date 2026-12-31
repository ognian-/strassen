"""Exact coefficient and integral controls for transporting the pentagons."""

import json
from itertools import product
from math import gcd
from pathlib import Path

from ..fiftynine.descent import check, compose, four, root
from ..fiftynine.gocstepphi import operator
from ..fiftynine.pentagon import H
from .bridgewalk import publish


def gauge(row):
    # On last two factors replace (u,v) by (phi*u, (phi-1)*v).
    out = []
    for j in range(0, 16, 4):
        a, b, c, d = row[j : j + 4]
        out.extend((-c + d, c, -a + b - c + d, a + c))
    return tuple(out)


def pooled(a, b):
    # Multiply in four separate copies of the golden field.
    out = [0] * 16
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    k = i & j
                    while True:
                        out[(i ^ j) | k] += x * y
                        if not k:
                            break
                        k = (k - 1) & (i & j)
    return tuple(out)


def minor(rows):
    # Invertibility modulo 101 certifies independence over Q.
    piv = {}
    for pos, r in enumerate(rows):
        v = [a % 101 for a in r]
        for k, t in piv.items():
            v = [(a - v[k] * b) % 101 for a, b in zip(v, t[1], strict=True)]
        if any(v):
            k = next(i for i, a in enumerate(v) if a % 101)
            inv = pow(v[k], -1, 101)
            piv[k] = (pos, [x * inv % 101 for x in v])
    return [[v[0] for v in piv.values()], list(piv)]


def rank_over_q(rows):
    # Fraction-free elimination with row gcd control.
    piv = {}
    for row in rows:
        a = list(row)
        for k, r in piv.items():
            if a[k]:
                a = [r[k] * x - a[k] * y for x, y in zip(a, r, strict=True)]
                d = gcd(*a)
                if d:
                    a = [x // d for x in a]
        if any(a):
            piv[next(j for j, x in enumerate(a) if x)] = a
    return len(piv)


def reader(known):
    # The bit selects one linear form at each of the four independent sites.
    return [
        [(1, x) for x in (0, 1)],
        [(2, x - 1) for x in (0, 1)],
        [(-2 * y - 1, 1) if known else (1, -2 * y) for y in (0, 1)],
        [(-2 * y, 1 - 2 * y) if known else (1, -2 * y) for y in (0, 1)],
    ]


def readings(f):
    A, B, C, D = f
    return [
        sum(
            H(x, y) * A[x][i] * B[x][j] * C[y][k] * D[y][l]
            for x, y in product(range(2), repeat=2)
        )
        for i, j, k, l in product(range(2), repeat=4)
    ]


def panels():
    op = operator()

    def select(a, b):
        return {
            k: v
            for k, v in sorted(op.items())
            if k[0] in a and k[1] in a and k[2] in b and k[3] in b
        }

    a = range(5)
    b = range(6)
    bare = select(a, a)
    base = select(a, b)
    alt = select(a, [*a, 6])
    shifted = {k: gauge(v) for k, v in base.items()}
    hybrid = {k: gauge(v) if k[2] == 5 else v for k, v in base.items()}
    twice = {i + j: pooled(v, w) for i, v in base.items() for j, w in bare.items()}
    six = select(b, b)
    data = {
        "scalar": list(bare.values()),
        "sixth": list(base.values()),
        "seventh": list(alt.values()),
        "whole": list(shifted.values()),
        "joint": list(base.values()) + list(shifted.values()),
        "vertices": list(hybrid.values()),
        "product": list(twice.values()),
        "six_by_six": list(six.values()),
    }
    minors = {name: minor(rows) for name, rows in data.items()}
    dims = {name: len(k[0]) for name, k in minors.items()}
    assert all(rank_over_q(rows) == dims[name] for name, rows in data.items())
    assert list(dims.values()) == [3, 5, 7, 5, 7, 7, 7, 8]

    def errors(source, chart):
        weights = readings(chart)
        wrong = []
        for (i, j, k, l), v in source.items():
            z = sum(x * y for x, y in zip(weights, v, strict=True))
            if z != 20 * (i == j and k == l):
                wrong.append([[i, j, k, l], z])
        return [len(wrong), wrong[:1]]

    err = [
        [errors(M, reader(h)) for h in (0, 1)]
        for M in (six, base, shifted, alt, hybrid)
    ]
    assert err[0][0][0] == err[1][0][0] == err[2][1][0] == 0
    assert err[1][1][0] and err[2][0][0]
    return {
        "ranks": dims,
        "minors": minors,
        "readers": [reader(0), reader(1)],
        "errors": err,
    }


def factor(M):
    a, b, c, d = M
    assert a * d == b * c
    x, y = (a, c) if a or c else (b, d)
    g = gcd(x, y)
    assert g > 0
    x, y = x // g, y // g
    u, v = (a // x, b // x) if x else (c // y, d // y)
    assert (x * u, x * v, y * u, y * v) == M
    return (x, y), (u, v)


def legs(lists):
    return [
        list(z) for side in lists for z in zip(*(factor(x) for x in side), strict=True)
    ]


def unit_controls():
    three = [
        [(1, 1, -4, -4), (0, -1, 0, 0), (0, 0, 1, 2), (0, 0, -5, -10)],
        [(3, 3, -6, -6), (2, 8, 2, 8), (0, -9, 0, 6), (-2, -2, 4, 4)],
    ]
    # Convert the older order control to the same functional on 1, t=1+sqrt(5).
    two = [
        [
            (a * c, a * (c - d), (a - b) * c, (a - b) * (c - d))
            for (a, b), (c, d) in zip(X, Y, strict=True)
        ]
        for X, Y in (root()[:2], root()[2:])
    ]
    bank = json.loads(
        (
            Path(__file__).resolve().parents[2] / "artifacts/campaign59/pentagon.json"
        ).read_text()
    )["maps"]
    results = []
    for D, table in ((2, two), (3, three)):
        maps = legs(table)
        seq = check(maps, [D * x for x in (1, 0, 4, 8, 32)])
        # Consecutive changes of basis realizing lambda(t) = 2h*lambda(1).
        variants = []
        for h in range(-4, 5):
            out = [list(z) for z in maps]
            if h % 2:
                out = [[(a, 2 * a - b) for a, b in z] for z in out]
                k = (h - 1) // 2
                # For lambda(t)=2, multiplying by 1+k(t-2) adds 4k.
                out[0] = [((1 - 2 * k) * a + k * b, 4 * k * a + b) for a, b in out[0]]
            else:
                k = h // 2
                out[0] = [(a + k * b, 4 * k * a + (1 + 2 * k) * b) for a, b in out[0]]
            want = [D, 2 * h * D]
            for _ in range(3):
                want.append(4 * want[-2] + 2 * want[-1])
            variants.append(check(out, want))
        prices = []
        lifted = []
        for side in table:
            p = next(
                t
                for t in (1, 2, 4)
                if all(
                    (t * b) % 2 == (t * c) % 2 == (t * d) % 4 == 0
                    for _, b, c, d in side
                )
            )
            prices.append(p)
            lifted.append(
                [(p * a, p * b // 2, p * c // 2, p * d // 4) for a, b, c, d in side]
            )
        lift = legs(lifted)
        Dgold = D * prices[0] * prices[1]
        check(lift, [Dgold * x for x in (1, 0, 1, 1, 2)])
        results.append(
            {
                "pair_maps": table,
                "maps": maps,
                "moments": seq,
                "shifted": variants,
                "golden_factors": prices,
                "lift": lift,
                "return": compose(lift, bank, Dgold),
            }
        )
    assert [r["return"][1] for r in results] == [20, 60]
    check(four(), [4, -4, 0, -4, -4])
    return results


def result():
    return {"coefficients": panels(), "order": unit_controls()}


if __name__ == "__main__":
    publish(result)
