"""LXIII. Two sparse thirteenths and one-sided exposure on the actual 49s."""

from fractions import Fraction as Q
from itertools import product
from math import lcm

from ..sixtyone.calibrations import old
from ..sixtyone.displaced49 import (
    OUT,
    OUTER,
    Basis,
    J,
    S,
    W,
    base,
    compose,
    dyad,
    incidence,
    line,
    merge,
    outer,
    phase,
    solver,
    sparse,
    vec,
)
from ..sixtytwo.displacedcost import old_data
from ._write import emit

ALT = (1, 2), (1, 3)
POINT = (1, -1, 2)
C = (6, 2, -2)
D = (-3, 1, 2)


def sumat(t):
    return [
        tuple(x + t * y for x, y in zip(a, b, strict=True))
        for a, b in zip(OUT, ALT, strict=True)
    ]


def width(m):
    def axis(U, j):
        return {2 * k + j: U[k] for k in range(2)}

    terms = [
        outer(axis(OUT[0], j), {k: 1})
        if not m
        else outer({k: 1}, {2 * j + l: OUT[1][l] for l in range(2)})
        for j, k in product(range(2), range(4))
    ]
    rank = Basis().include(base + terms)
    assert rank == 13
    ordinary = old_data(0)[0]
    ax = list(
        zip(
            *(
                line(dyad(OUT[0], a) if not m else dyad(a, OUT[1]), ordinary)
                for a in ((1, 0), (0, 1))
            ),
            strict=True,
        )
    )
    vertices = set()
    for (i, j), (k, l), q, z in product(ax, ax, (1, -1), (1, -1)):
        if w := i * l - j * k:
            x, y = Q(q * l - j * z, w), Q(i * z - q * k, w)
            Wt = [abs(a * x + b * y) for a, b in ax]
            if min(Wt) >= 1:
                vertices.add((sum(Wt), x, y))
    assert min(vertices)[0] == 14
    return [rank, ax, [[str(v) for v in x] for x in sorted(vertices)]]


def recover(i, record):
    ordinary, c, inner = old_data(i)
    s, x, a, u, v, A, E, z = record[3]["witness"]
    L, R = phase(*S[s], x, 1)
    g = outer(L, R)
    pos = solver(base + J)
    corr = tuple(-int(y) for y in pos(g)[:7])
    h = record[1]

    def gather(w):
        return sparse(tuple(-j for j in w[:7]), base)  # old component only

    def sums(r, t):
        out = dict(r)
        for k, v in t.items():
            out[k] = out.get(k, 0) + v
            if not out[k]:
                del out[k]
        return out

    H = base + [
        sums(gather(w), sparse(z, J)) for w, z in zip(inner[4:], h, strict=True)
    ]
    assert Basis().include(H + [g]) == 11
    rows = [outer(q, d, 16) for q, d in product(base, H)]
    qr = merge(OUTER, compose(u, v, a))
    new = [p for j in POINT for p in merge(compose(*sumat(j)), [(vec(L), vec(R))])] + qr
    rows += incidence(new)
    parity = (
        tuple(6 * k for k in dyad(c, A[:10]))
        + tuple(A[10] * k for k in C for j in range(2))
        + (-6 * E,) * 4
    )
    assert len(rows) == len(parity) == 80 and Basis().include(rows) == 79
    assert all(parity) and not sparse(parity, rows)
    bills = []
    for r in (4, 1):
        alpha = tuple(r * x - y for x, y in zip(dyad(*OUT), dyad(*ALT), strict=True))
        beta = tuple(line(alpha, ordinary))
        read = (
            tuple(6 * k for k in dyad(beta, corr + (0,) * 3))
            + tuple(r * x - y for x, y in zip(C, D, strict=True) for j in range(2))
            + (0,) * 4
        )
        assert sparse(read, rows) == outer(
            sparse(tuple(6 * z for z in alpha), W), sparse(z, J), 16
        )
        bills.append([beta, read])
    oldrows = [
        tuple(6 * q for q in dyad(b, d)) + (0,) * 10
        for b, d in product(ordinary, inner[:4])
    ]
    oldrows.extend(
        tuple(6 * q for q in dyad(b, d)) + (0,) * 10
        for d, b in product(inner[4:], ordinary)
    )
    answers = oldrows + [r for b, r in bills]
    peaks = []
    mult = 1
    for j, p in enumerate(parity):
        if j >= 70 and not any(r[j] for r in answers):
            # These displaced purchases are each used after every contributing old erasure.
            assert j >= 76
        loss = []
        for t, r in enumerate(answers):
            q = [x * p - r[j] * y for x, y in zip(r, parity, strict=True)]
            assert q[j] == 0
            den = abs(p) * 6
            from math import gcd

            mult = lcm(mult, den // gcd(*q, den))
            loss.append((Q(sum(map(abs, q)), den), Q(sum(map(abs, q[:70])), den), t))
        peak, _, t = max(loss)
        tail, b = max((b, t) for l, b, t in loss)
        peaks.append([str(peak), t, str(tail), b])
    mx = [max(map(abs, a)) for a in zip(*inner, strict=True)]
    budget = max(sum(map(abs, t)) for t in inner)
    keep = [
        j
        for j in range(10)
        if j not in ({5, 6, 9} if i in (3, 4) else {5, 6} if i == 5 else set())
    ]
    return {
        "lower": [mx, budget, keep, 14 * sum(mx[j] for j in keep) - 4 * budget],
        "parity": parity,
        "targets": bills,
        "multiplier": mult,
        "height": max(abs(v) for p in new for g in p for v in g),
        "physical": new,
        "peaks": peaks,
        "gain": [str(max(Q(r[k]) for r in peaks)) for k in (0, 2)],
    }


def run():
    data = old(61, "displaced49")
    return {
        "oneside": [width(m) for m in (0, 1)],
        "banks": [
            recover(i, h) for i, h in enumerate(data["fixed"] + [data["variable"]])
        ],
    }


if __name__ == "__main__":
    emit(run)
