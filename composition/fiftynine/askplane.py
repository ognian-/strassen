"""Feedback on a signed octonion table, including an unknown incidence plane."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb

import numpy as np

from .fanoprobes import EDGES
from .mixed import coef, data


def vectors(n):
    # At n=4 an axis of length two is equivalent to an axis at cost one.
    for p in combinations(range(7), n):
        for s in product((-1, 1), repeat=n - 1):
            v = np.zeros(7, np.int64)
            v[list(p)] = (1, *s)
            yield v


def pairs(k):
    for j in range(1, k // 2 + 1):
        for a in vectors(j):
            for b in vectors(k - j):
                if 2 * abs(a @ b) <= j:
                    yield a, b


@cache
def queries(k):
    rows = {}
    for a, b in pairs(k):
        w = coef(a, b)
        if next(t for t in w if t) < 0:
            b, w = -b, -w
        rows.setdefault(tuple(w), (a, b))
    keys = sorted(rows)
    A = data() @ (15 ** np.arange(7, dtype=np.int64))
    Y = np.array(keys) @ A.T
    return [rows[x] for x in keys], Y


def parts(group, x):
    S = {}
    for a in group:
        S.setdefault(int(x[a]), []).append(a)
    return sorted(map(tuple, S.values()), key=lambda t: -len(t))


@cache
def first(group, bill):
    """First winning question for this list of charges, or -1."""
    if len(group) < 2:
        return 0
    _, Y = queries(bill[0])
    if len(bill) == 1:
        a = np.sort(Y[:, group], axis=1)
        good = np.flatnonzero((a[:, 1:] != a[:, :-1]).all(axis=1))
        return int(good[0]) if len(good) else -1
    for j, y in enumerate(Y):
        if all(first(t, bill[1:]) >= 0 for t in parts(group, y)):
            return j
    return -1


def menu(bill):
    pop = tuple(range(480))
    j = first(pop, bill)
    if j < 0:
        return [bill, False]

    def tree(g, S):
        if len(g) < 2:
            return [g[0]]
        v = first(g, S)
        (a, b) = queries(S[0])[0][v]
        if len(S) == 1:
            return [a.tolist(), b.tolist()]
        return [
            a.tolist(),
            b.tolist(),
            [[z[0], tree(z, S[1:])] for z in parts(g, queries(S[0])[1][v])],
        ]

    return [bill, True, tree(pop, bill)]


def lower():
    # Allow every last question of price up to the available credit.
    # After an initial ordinary reading, two more ordinary readings
    # cannot suffice by the four independent signs on any given plane.
    rows = []
    for k in (2, 3, 4):
        _, A = queries(k)
        proofs = []
        for y in A:
            g = next(
                t
                for t in parts(range(480), y)
                if len(t) > 1 and all(first(t, (j,)) < 0 for j in range(2, 7 - k))
            )
            proofs.append(g[0])
        rows.append([k, len(proofs), sorted(Counter(proofs).items())])
    return rows


def second():
    g = np.flatnonzero(data()[:, 0, 2] == 1)
    assert len(g) == 48
    (a, b) = next(
        (a, b)
        for a, b in queries(5)[0]
        if len(np.unique(np.einsum("ntk,t->nk", data()[g], coef(a, b)), axis=0))
        == len(g)
    )
    # Price the normalized second response in this particular first cell.
    Z = data()[g] @ (15 ** np.arange(7, dtype=np.int64))
    V = queries(5)[1][:, g]
    ids = np.flatnonzero((np.diff(np.sort(V, axis=1), axis=1) != 0).all(axis=1))
    counts = Counter()
    for j in ids:
        x, y = queries(5)[0][j]
        Y = np.einsum("ntk,t->nk", data()[g], coef(x, y))
        assert np.array_equal(coef(x, y) @ Z.T, V[j])
        i, l = np.triu_indices(48, 1)
        m = ((Y[i] - Y[l]) ** 2).sum(axis=1).min()
        counts[str(Fraction(int(m), int((x @ x) * (y @ y))))] += 1
    return [a.tolist(), b.tolist(), sorted(counts.items())]


def hamming():
    T = data() @ np.arange(1, 8)
    planes = {}
    for row in T:
        points = tuple(abs(x) for x in row.tolist())
        lines = tuple(
            sorted(
                {
                    tuple(sorted([a, b, x - 1]))
                    for (a, b), x in zip(EDGES, points, strict=True)
                }
            )
        )
        signs = sum(
            1 << j for j, (a, b, c) in enumerate(lines) if row[EDGES.index((a, b))] < 0
        )
        planes.setdefault(lines, []).append(signs)
    common = Counter(len(set(x) & set(y)) for x, y in combinations(planes, 2))
    hits = []
    first_counts = []
    for group in planes.values():
        C = sorted(z ^ group[0] for z in group)
        assert len(set(C)) == 16
        triples = [z for z in C if z.bit_count() == 3]
        assert set(C) == {0, 127, *triples, *(127 ^ x for x in triples)}
        assert len(triples) == 7 and all(
            sum(x & y == y for x in triples) == 1
            for y in range(128)
            if y.bit_count() == 2
        )
        for k in range(1, 7):
            rem = 9 - k
            bills = []
            for subset in combinations(range(7), k):
                m = sum(1 << t for t in subset)
                for j in subset:
                    total = 0
                    for y in C:
                        d = (y & m).bit_count() + ((y >> j) & 1)
                        total += sum(comb(rem, u) for u in range(3 - d))
                    bills.append(total)
            row = [k, min(bills), max(bills), 1 << rem]
            assert min(bills) > 1 << rem
            if len(hits) < 6:
                hits.append(row)
            else:
                assert row == hits[k - 1]
        for j in range(7):
            M = 127 ^ (1 << j)
            norm = [z & M for z in C]
            assert len(set(norm)) == 16
            assert (
                max(
                    sum((x ^ y).bit_count() <= 1 for y in norm)
                    for x in range(128)
                    if x & M == x
                )
                <= 2
            )
        # The 7-line Hamming decoding cells partition the full cube.
        for x in range(128):
            c = [y for y in C if (x ^ y).bit_count() <= 2]
            if x in C:
                assert c == [x]
            else:
                assert len(c) == 4
        first_counts.append(len(group))
    assert first_counts == [16] * 30 and max(common) == 3
    return {"planes": sorted(common.items()), "repeat": hits}


def run(times=None, inputs=None):
    rows = [
        menu(v)
        for v in [(2, 5), (3, 4), (4, 3), (5, 2), (2, 2, 3), (2, 3, 2), (3, 2, 2)]
    ]
    return {
        "queries": [len(queries(k)[0]) for k in range(2, 6)],
        "menus": rows,
        "two": second(),
        "under_seven": lower(),
        "signs": hamming(),
    }
