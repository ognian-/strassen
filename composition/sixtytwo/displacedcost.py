"""Loss charges under arbitrary rescaling of the six new dyad directions."""

from fractions import Fraction as Q
from itertools import product
from math import gcd

from ..sixtyone.calibrations import old
from ..sixtyone.displaced49 import (
    OUT,
    Basis,
    J,
    S,
    W,
    base,
    dyad,
    interior,
    line,
    outer,
    phase,
    solver,
    tau_set,
)
from ._write import emit


def old_data(i):
    H = (
        [x for x, v in interior(tau_set[i])]
        if i < 5
        else [outer(*phase(*S[j], k, 1)) for j, k in ((0, 1), (0, 2), (1, -2))]
    )
    pos = solver(base + J)
    ordinary = [tuple(map(int, pos(x)[:7])) for x in W]
    c = tuple(map(int, line(dyad(*OUT), ordinary)))
    inner = [x + (0,) * 3 for x in ordinary] + [
        tuple(-int(v) for v in pos(g)[:7]) + tuple(int(j == k) for j in range(3))
        for k, g in enumerate(H)
    ]
    return ordinary, c, inner


def directions():
    def axis(U, j):
        return {2 * k + j: U[k] for k in range(2)}

    support = [
        outer(axis(OUT[0], j), {2 * k + l: OUT[1][l] for l in range(2)})
        for j, k in product(range(2), repeat=2)
    ]
    rank = Basis().include(base + support)
    assert rank == 10
    return rank


def reprice(menu, rows):
    n = menu["parity"]
    terms = menu["terms"]

    def reciprocal(A, integer):
        m = max(map(abs, A))
        if not integer:
            return Q(m, 6)
        g = gcd(*A)
        return Q(g, 6 // (m // g))

    def tail(integer):
        return [reciprocal(a, integer) * reciprocal(b, integer) for a, b in terms]

    pricing = [[Q(1)] * 6, tail(True), tail(False), [Q(0)] * 6]
    worst = [(Q(-1),)] * 4
    for i, d in enumerate(rows):
        for j, p in enumerate(n):
            h = d[j]
            if not h and j != d.index(0):
                continue
            r = [abs(p * x - h * y) for x, y in zip(d, n, strict=True)]
            fixed = sum(r[:70])
            for w, t in enumerate(pricing):
                value = Q(
                    fixed + sum(x * y for x, y in zip(t, r[70:], strict=True)), abs(p)
                )
                worst[w] = max(worst[w], (value, i, j))
    assert str(worst[0][0]) == menu["peak"]
    return [[str(v), i, j] for v, i, j in worst]


def review(i, record):
    ordinary, c, inner = old_data(i)
    maximum = [max(map(abs, a)) for a in zip(*inner, strict=True)]
    budget = max(sum(map(abs, v)) for v in inner)
    total = sum(maximum)
    lower = 14 * total - 2 * budget
    if i in (3, 4):
        lower = 7 * total - 2 * budget
    if i == 5:
        lower = 14 * (total - maximum[5] - maximum[6]) - 2 * budget
    assert lower > 100
    rows = [dyad(x, y) + (0,) * 6 for x, y in product(ordinary, inner[:4])]
    rows.extend(dyad(x, y) + (0,) * 6 for y, x in product(inner[4:], ordinary))
    s, x, *_ = record[3]["witness"]
    corr = tuple(-int(x) for x in solver(base + J)(outer(*phase(*S[s], x, 1)))[:7])
    rows.append(dyad(c, corr + (0,) * 3) + (1, 1, 0, 0, 0, 0))
    return {
        "max": maximum,
        "budget": budget,
        "lower": lower,
        "mixed": reprice(record[3], rows),
        "separated": reprice(record[4], rows),
    }


def run():
    data = old(61, "displaced49")
    return {
        "rank": directions(),
        "banks": [
            review(i, r) for i, r in enumerate(data["fixed"] + [data["variable"]])
        ],
    }


if __name__ == "__main__":
    emit(run)
