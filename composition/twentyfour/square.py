"""Exact three-copy CZ maps, one-spare-span controls and polynomial replay."""

from collections import Counter
from itertools import product

from .. import eto_pilot as pilot
from .slack import classify, scan, walsh


def table():
    # Order a, a', b, b'. Entries (constant, linear), with common denominator two.
    return [
        [[0, (1, 8), 1, 0], [2, 0, 0, 0], [0, 0, 0, -4]],
        [
            [0, 0, (-2, 4), 1, 0, 1, 0, 0],
            [0, (0, -8), 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, (0, 8), (0, -4)],
        ],
        [[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1]],
        [
            [0, 0, (0, 12), 1, 0, 0, 0, 0],
            [1, (1, 10), 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, (0, 4), -1, (0, 4), (0, 4)],
            [0, 0, 0, 0, 0, 0, (-1, -6), -1],
        ],
    ]


def source(k=-1):
    for x, y, e in product(range(4), range(4), range(2)):
        yield (x, 2 * x + e, y, 2 * y + e), k ** (2 - (x | y).bit_count())


def poly(v):
    return v if isinstance(v, tuple) else (v, 0)


def replay(k):
    maps = table()
    levels = [[] for _ in range(5)]
    for out in product(range(3), range(3), range(4), range(4)):
        coeff = [0] * 5
        for indices, c in source(k):
            terms = [c]
            for a, i, j in zip(maps, out, indices):
                u, v = poly(a[i][j])
                terms = [u * x + v * y for x, y in zip(terms + [0], [0] + terms)]
            coeff = [a + b for a, b in zip(coeff, terms)]
        if k == -1:
            assert coeff[0] == 0 and coeff[1] == 16 * int(
                out[0] == out[1] and out[2] == out[3]
            )
        for r, v in enumerate(coeff):
            if v:
                levels[r].append([out, v])
    if k == -1:
        assert list(map(len, levels)) == [0, 12, 12, 4, 0]
    else:
        assert levels[0]
    return levels


def balanced():
    # The input words here are *uncomplemented* CZ words.
    a = [(i, x) for i, x in zip([0, 1, 0, 1, 0, 1, 2, 3], [1, 1, 1, -1, 1, -1, -1, -1])]
    b = list(zip([2, 2, 0, 2, 1, 3, 3, 3], [-1, 1, 1, 1, 1, -1, -1, -1]))
    C = [[walsh(x ^ 7, y ^ 7) for y in range(8)] for x in range(8)]
    raw = pilot.extract(C, a[::-1], b[::-1], 1)
    maps = []
    for group in (a[::-1], b[::-1]):
        for weighted in [False, True]:
            maps.append(
                [
                    [int(i == k) * (p if weighted else 1) for k, p in group]
                    for i in range(4)
                ]
            )
    # Full dense check, also tensoring the maps with the identity on a returned edge.
    for i, j, k, h in product(range(4), repeat=4):
        value = sum(
            C[x][y] * maps[0][i][x] * maps[1][j][x] * maps[2][k][y] * maps[3][h][y]
            for x, y in product(range(8), repeat=2)
        )
        for r, t in product(range(2), repeat=2):
            assert value * (r == t) == int(i == j and k == h and r == t)
    return dict(**raw, maps=maps, returned=2)


def edge(A, D, factor):
    # Unassisted maps are identities, assisted a' scales by L[x,j]
    # and b' projects onto its own y=j (coincident columns may be merged).
    unique = {}
    selectors = []
    for col in zip(*D):
        selectors.append(unique.setdefault(col, len(unique)))
    L = list(map(list, zip(*unique)))
    assert all(
        x * L[i][selectors[j]] == factor
        for i, row in enumerate(A)
        for j, x in enumerate(row)
    )
    return dict(
        size=[len(A), len(A[0])],
        factor=factor,
        wire=len(unique),
        selector=selectors,
        alphabet=sorted(Counter(x for r in L for x in r).items()),
    )


def assisted():
    A = pilot.labels.matrix(pilot.labels.KEYS)
    z = edge(A, [[6 // x for x in r] for r in A], 6)
    assert z["wire"] == pilot.reciprocal()["unit_wire"]
    signs = pilot.phase()
    d = signs["bank"]
    quartic = []
    for cols in [range(4), [0, 3]]:
        D = [[r[i] for i in cols] for r in d]
        quartic.append(edge([[9 // x for x in r] for r in D], D, 9))
    assert signs["ranks"] == [t["wire"] for t in quartic]
    # No return at the same full dimensions on the CZ sign source:
    # grouping aa' vs bb' would lose rank in the forward direction,
    # but full local flattenings force invertible maps on every site.
    H = [[walsh(x, y) for y in range(8)] for x in range(8)]
    return dict(
        theory=z,
        quartic=quartic,
        walsh=edge(H, H, 1),
        catalyst_cuts=[[8 * w, w] for w in range(1, 9)],
    )


def run(times, inputs):
    result = {r: scan(r, 1 if r == 4 else 2) for r in [4, 3, 5]}
    for r in (3, 5):
        assert set(result[r]["counts"]) <= {"determinant", "support"}
    for t in result.values():
        for label, (_, _, f) in t["examples"].items():
            assert classify(f) == label
    return dict(
        balanced=balanced(),
        search=result,
        controls=pilot.controls(),
        assisted=assisted(),
        denominator=16,
        maps=table(),
        polynomial={k: replay(k) for k in [-1, 1, 3]},
        tight=pilot.cross_check_45(),
        singletons=[pilot.singleton_test(s) for s in [[0, 1, 2, 3], [0, 1, 2, 4]]],
    )
