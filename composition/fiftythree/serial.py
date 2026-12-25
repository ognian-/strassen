"""Checked terminal costs for marks kept, erased and disclosed by a single bit."""

from fractions import Fraction as Q
from itertools import product
from math import lcm

from ._serial import compose, first, graph
from .common import old


def probes():
    yield [Q(65, 4), Q(21, 2), Q(12)], Q(3, 4)
    yield [Q(134, 7), Q(12), Q(185, 7)], Q(10)
    yield [Q(23), Q(18), Q(19)], Q(17)
    yield [Q(17), Q(11), Q(8)], Q(1)
    for d, (_, t, _) in zip([1, 4, 9, 17], old("chiral")["first"]):
        yield list(map(Q, t)), Q(d)


def test(prices, base):
    e = lcm(*(q.denominator for q in [*prices, base]))
    P = [int(q * e) for q in prices]
    # The fixed costs 9,8,4 must be in the same units as the other charges.
    rows = []
    for a in (False, True):
        for d in (int(e * base), 0):
            for i, j in product(range(3), repeat=2):
                g = graph(i, a)
                G = graph(j, a)
                M, S, H, C = compose(g, G, P, d, unit=e)
                X, Y = [first(G, P, d, [(0, 0)] * 3, k, e) for k in range(2)]
                assert list(zip(X, Y)) == [
                    (min(q for q, r in L), min(r for q, r in L)) for L in M
                ]
                assert S[:2] == H[:2] and S[-1] <= H[-1]
                if not d:
                    assert S == H
                if a and not i:
                    assert S == H
                if not a and j <= 1:
                    assert S == H
                reset = [(X[-1], Y[-1])] * 3
                T = first(g, P, d, reset, unit=e)[-1]
                U = min(first(g, P, d, [pair] * 3, unit=e)[-1] for pair in M[2])
                assert T <= U
                if j == 2 and i == 0 and base and d:
                    q = next(
                        (
                            x
                            for x in old("chiral")["first"]
                            if list(map(Q, x[1])) == prices
                        ),
                        None,
                    )
                    if q:
                        assert list(X) == [e * Q(pair[int(a)]) for pair in q[2][0]]

                def pack(L):
                    out = []
                    for x in L:
                        assert x.denominator == 1
                        out.append(int(x))
                    return out

                rows.append(
                    [
                        a,
                        d,
                        i,
                        j,
                        [pack(l) for l in M[2]],
                        pack(S),
                        pack(H),
                        pack(t[-1] for t in C),
                        pack([T, U]),
                    ]
                )
    return {"unit": e, "fees": [*P, int(base * e)], "cases": rows}


def run(times, inputs):
    z = [test(p, d) for p, d in probes()]
    front = []
    for entries, (a, i, j, w) in zip(
        z,
        [
            (True, 1, 0, Q(1, 4)),
            (False, 0, 2, Q(2, 7)),
            (True, 1, 1, Q(3)),
            (True, 2, 2, Q(1)),
        ],
    ):
        row = next(
            row for row in entries["cases"] if row[:4] == [a, entries["fees"][-1], i, j]
        )
        assert row[6][-1] - row[5][-1] == w * entries["unit"]
        front.append([a, i, j, str(w)])
    return {"front": front, "table": z}
