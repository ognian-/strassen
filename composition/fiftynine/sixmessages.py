"""An exact reduction of the 37-law decision problem to six forbidden names."""

import json
from collections import Counter
from functools import cache
from itertools import combinations, product

from .diagnosis import variants

REQUIRES = ("tappairs", "diagnosis")
MARKS = [12, 13, 16, 26, 30, 34]
PACK = [
    (0, [12, 23, 29, 32]),
    (1, [10, 21, 26, 33]),
    (6, [11, 13, 14, 35]),
    (7, [17, 18, 28, 30]),
    (17, [8, 9, 16, 31]),
    (22, [1, 22, 34, 36]),
]


def control(inputs):
    laws = json.loads((inputs / "diagnosis.json").read_text())
    weights = [
        w for w, *_ in json.loads((inputs / "tappairs.json").read_text())["winners"]
    ]
    A = list(variants(weights, laws["conflicts"]))
    assert len(A) == 24 and len({j for _, U in PACK for j in U}) == 24
    witnesses = []
    for _, g in A:
        witnesses.append(next([x, y] for x in MARKS for y in MARKS if g[x] >> y & 1))
    for k, H in PACK:
        g = A[k][1]
        assert all(
            i in H or j in H or not g[i] >> j & 1
            for i, j in product(range(37), repeat=2)
        )
    return {"forbidden": MARKS, "witnesses": witnesses, "independent_complements": PACK}


def systems():
    # Up to sign there are 32 columns of six signs. The sixth sign is positive.
    @cache
    def close(S):
        # The odd test asks for every signed row sum >= -1.
        # At even length this asks for >= 0 by parity.
        for choices in product((1, -1), repeat=len(S)):
            if all(
                sum(s * (1 - 2 * (v >> j & 1)) for s, v in zip(choices, S, strict=True))
                >= -1
                for j in range(6)
            ):
                return True
        return False

    maximal = []
    hist = Counter()

    def good(S):
        return any(close(tuple(sorted(T))) for T in combinations(S, 4))

    def visit(S, R):
        hist[len(S)] += 1
        if len(S) % 2:
            assert close(S)
        if len(S) >= 7:
            assert good(S)
        if len(S) == 10:
            assert any(close(T) for T in combinations(S, 6))
        if len(S) == 6 and not good(S):
            # Two more columns need not belong to this clique.
            # The six original columns already have a common word.
            assert close(S)
            maximal.append(S)
        for i in R:
            visit((*S, i), [j for j in R if i < j and i & j and i & ~j and j & ~i])

    visit((), list(range(32)))
    assert max(hist) == 10 and len(maximal) == 15
    return {"sizes": sorted(hist.items()), "six": maximal}


def examples():
    # Balanced sign columns orthogonal to the all-ones vector.
    from itertools import permutations

    cols = [m for m in range(32) if m.bit_count() == 3]
    assert len(cols) == 10

    def det(v):
        def term(I):
            neg = sum(i > j for a, i in enumerate(I) for j in I[a + 1 :])
            neg += sum((x >> k) & 1 for x, k in zip(v, I, strict=True))
            return (-1) ** neg

        return sum(term(I) for I in permutations(range(5)))

    basis = next(I for I in combinations(cols, 5) if det(I))

    def far(X):
        return all(
            max(
                sum(((x >> j) ^ y) & 1 for x, y in zip(X, R, strict=True))
                for j in range(6)
            )
            > len(X) // 2
            for R in product(range(2), repeat=len(X))
        )

    eight = [7, 11, 13, 14, 19, 28, 7, 7]
    assert all(far(x) for x in combinations(cols, 2))
    assert all(far(x) for x in combinations(eight, 4))
    return {
        "columns": cols,
        "basis": basis,
        "minor": det(basis),
        "four_survivors": eight,
    }


def run(times, inputs):
    return {**control(inputs), **systems(), **examples()}
