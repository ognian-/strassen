"""Reconstruct the physical masks, outcomes, and omitted directions independently."""

from collections import Counter
from functools import reduce
from itertools import combinations as choose
from itertools import product
from operator import and_, xor

from composition.fiftyeight.paired import F
from composition.fiftyseven.choicesbase import past
from composition.sixtysix.observations_joint import FROZEN


def load(tag):
    return past(66, "observations_" + tag)


def test_joint():
    D = load("joint")

    def stock(j):
        return [
            list(
                product(
                    *(
                        [
                            [v for v in range(64) if v.bit_count() == 3 and v & x == x]
                            for x in q
                        ]
                    )
                )
            )
            for q in past(59, "nine")["other"][j][1]
        ]

    def check(S):
        covers = [
            [
                sum(
                    (min((x & ~v).bit_count(), 2) == 2) << k
                    for k, t in enumerate(S)
                    for v in [t[i]]
                )
                for x in F
            ]
            for i in range(3)
        ]
        return min((a & b & c).bit_count() for a, b, c in product(*covers))

    T = stock(125)
    sets = [{T[i][u] for i, R in enumerate(M) for u in R} for M, _ in D["menu"]]
    assert not set.intersection(*sets) and all(
        len(S) == 49 and check(S) > 0 for S in sets
    )
    assert set(map(tuple, D["disjoint"][2])).isdisjoint(sets[0])
    j, Q = FROZEN
    A = stock(j)
    fixed = {A[t // 64][t % 64] for t in Q}
    assert len(fixed) == 88 and check(fixed) >= 2
    assert [z[0] for _, z, _ in D["trials"]] == [True, False]


def test_cross():
    rows, tri = load("parallel")
    assert len(rows) == len({leaf for leaf, _, _ in rows}) == 12 and tri
    assert Counter(x for _, r, _ in rows for x in r).most_common()[-1][1] == 2
    D = load("cross")
    assert [len(x[-1]) for x in D["walsh"]["results"]] == [0, 0, 120]
    for bad, v, L, X in D["squares"]:
        pairs = [p for p in choose(range(5), 2) if list(p) not in bad]
        cols = [0] * 7
        for j, (u, t) in enumerate(zip(X, choose(range(5), 3), strict=True)):
            s = 0
            for b, x in zip(u, t, strict=True):
                for i, p in enumerate(pairs):
                    if (
                        b
                        and x in p
                        and set(p) <= set(t)
                        and v >> next(iter(set(t) - set(p))) & 1
                    ):
                        s ^= 1 << i
            assert L[j] == s
            for i in range(7):
                cols[i] |= (s >> i & 1) << j
        assert (
            min(
                reduce(xor, L0).bit_count()
                for i in range(1, 8)
                for L0 in choose(cols, i)
            )
            == 2
        )


def test_gates():
    Q = load("digits")
    assert {t[0] for t in Q["raw"]} == {3}
    assert [v[0] for v in Q["installed"]] == [4] * 4 + [0] + [4] * 3
    for pair, _, _, _, (_, _, rows) in Q["failures"]:
        X = [
            sum(
                ((2 * (h % 1024) + h // 1024 * u) % 2048) << (11 * k)
                for k, u in enumerate(pair)
            )
            for h, _ in rows
        ]
        W = [sum((x >> k & 1) << j for j, x in enumerate(X)) for k in range(22)]
        assert all(
            not reduce(and_, u, (1 << len(X)) - 1).bit_count() % 2
            for j in range(5)
            for u in choose(W, j)
        )
        assert reduce(xor, (t for _, t in rows))


def test_calendars():
    for fixed, short, u, b, a, L in load("banks")["runs"]:
        assert (b, a) == ((6 * u - 3, 4 * u + 1) if short else (8 * u - 5, 6 * u - 1))
        assert max(x[1] for x in L) <= (b if fixed else a)
    A = load("names")
    assert all(F == [0] for _, F in A["local"])
    assert [sum(t[3][:2]) for t in A["summaries"].values()] == [9, 8]


def test_sites():
    for k, n, s, pins, cost, _, _, rows in load("lifts"):
        shared = [tuple(x for x, _, _ in S) for S, _ in rows if len(S) > 1]
        assert len(shared) == cost
        assert all(g == tuple(range(s)) or k == 7 and g == (2, 3) for g in shared)
        assert len({tuple(sorted(t)) for _, t in rows}) == len(rows)
        assert len(pins) == k and n == 9 * k


def test_extension():
    A = load("boundary")["signed"]
    assert [len(w) for _, _, _, w in A] == [0, 162, 8, 0, 0, 0, 12]
    assert [z for _, _, z, _ in A] == [0, 0, 2, 0, 0, 0, 0]
    for simple, _, _, t, e, u, changed, _, _ in load("halves"):
        assert simple == (t in (0, e, u, e ^ u))
        assert len(changed) == 18 and reduce(xor, changed)
    assert [len(v[0]) for v in load("path")["trials"]] == [12] * 5
    assert max(t[-1] for t in load("prices")["rates"]) > 1.0680736


def test_frozen_bound():
    prices = {
        1: 2,
        2: 2,
        9: 2,
        11: 1,
        12: 2,
        18: 2,
        19: 1,
        20: 1,
        21: 1,
        23: 1,
        28: 2,
        29: 1,
        47: 1,
    }

    def serve(p, i):
        return (F[i] & ~p).bit_count() >= 2

    P = past(59, "nine")["other"][0][1]
    for j, w in enumerate(P):
        for x, y, z in product(
            *[[p for p in range(64) if p.bit_count() == 3 and v & p == v] for v in w]
        ):
            price = sum(
                c
                for k, c in prices.items()
                for i in [1, 2]
                if serve(x, i) and serve(y, k // 9) and serve(z, k % 9)
            )
            assert price <= 2 * int(j >= 5)
    assert sum(prices.values()) == 19
