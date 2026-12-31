"""Travel, decision date and a paid marker on the six-site cyclic reversal."""

from functools import lru_cache
from itertools import combinations, product
from math import gcd

from ..lix_pilot.tetrahedral import det
from ._edge import (
    MARK,
    PILOT,
    A,
    I,
    alphabet,
    determinant,
    inv,
    links,
    smith,
    times,
    tr,
    word,
)


def rotation(L, k, v):
    return [
        word(alphabet(L if j == k else A)[s] for j, s in reversed(list(enumerate(t))))
        for t in (v, v[::-1])
    ]


def readings(L):
    P = list(zip(*(rotation(L, k, PILOT) for k in range(6)), strict=True))
    D = [[determinant(L) * (1 + determinant(M) - tr(M)) for M in row] for row in P]
    S = [[smith(M) for M in row] for row in P]
    return D, S


def histories(X, hidden):
    return [
        tuple(x[(i + s * j) % 6] for j in range(6))
        for x in X
        for s in ((1, -1) if hidden else (1,))
        for i in range(6)
    ]


def canonical(X):
    group = {}
    return tuple(tuple(group.setdefault(k, len(group)) for k in x) for x in X)


def needed(X, hidden):
    return _needed(canonical(X), hidden)


@lru_cache(None)
def _needed(X, hidden):
    Z = histories(X, hidden)
    h = len(Z) // 2
    if not set(Z[:h]).isdisjoint(Z[h:]):
        return (), ()

    def good(L):
        a, b = [{tuple(row[j] for j in L) for row in side} for side in [Z[:h], Z[h:]]]
        return a.isdisjoint(b)

    # A path with m moves visits a connected arc of size <=m+1.
    fixed = []
    best = 7
    for r in range(1, 7):
        t = next(
            (
                [0, *w]
                for m in range(6)
                for w in combinations(range(1, m + 1), r - 1)
                if good([0, *w])
            ),
            None,
        )
        if t and t[-1] < best:
            best = t[-1]
            fixed.append((r, best, tuple(t)))

    @lru_cache(None)
    def cost(S, x, r):
        if S[-1] < h or S[0] >= h:
            return 0
        if not r:
            return 100
        opt = 100
        for y in range(6):
            parts = {}
            for i in S:
                parts.setdefault(Z[i][y], []).append(i)
            if len(parts) < 2:
                continue
            u = min((x - y) % 6, (y - x) % 6)
            opt = min(opt, u + max(cost(tuple(K), y, r - 1) for K in parts.values()))
        return opt

    best = 100
    adaptive = []
    for r in range(1, 7):
        price = cost(tuple(range(2 * h)), 0, r)
        if price < best:
            best = price
            adaptive.append((r, price))
            if best < r:
                break
    assert fixed and adaptive
    return tuple(fixed), tuple(adaptive)


def controls(L):
    D, S = readings(L)
    return {
        "link": L,
        "signed": D,
        "smith": S,
        "precision": [
            [
                [k, needed([[a % (2**k) for a in row] for row in D], hidden)]
                for k in range(1, 9)
            ]
            for hidden in [False, True]
        ],
        "sizes": [
            [
                p,
                *[
                    needed(
                        [[gcd(a, p) * gcd(b, p) for a, b in row] for row in S], hidden
                    )
                    for hidden in [False, True]
                ],
            ]
            for p in (2, 3, 4, 5, 7, 9, 11, 13, 17, 19, 23, 25)
        ],
        "size_full": [needed(S, h) for h in [False, True]],
    }


def census():
    by = []
    for sign in [1, -1]:
        for height in [1, 2]:
            bank = list(links(height, sign))
            D = [readings(L) for L in bank]
            for k in range(1, 9):
                for hidden in [False, True]:
                    parts = {}
                    for L, (d, _) in zip(bank, D, strict=True):
                        fixed, adaptive = needed(
                            [[a % (2**k) for a in row] for row in d], hidden
                        )
                        curve = (tuple(t[:2] for t in fixed), adaptive)
                        parts.setdefault(curve, []).append(L)
                    by.append(
                        [
                            sign,
                            height,
                            k,
                            hidden,
                            [
                                [f, g, len(L), L[0]]
                                for (f, g), L in sorted(parts.items())
                            ],
                        ]
                    )
    return by


def boards(L, start, broken=False):
    G = [(1, 2, 0, 1), (0, -1, 1, 1), (1, 0, 3, -1), (0, 1, 1, 0), A, I]
    result = []
    for r in [0, 1]:
        C = [[0] * 12 for _ in range(12)]
        w = PILOT if not r else PILOT[::-1]
        for j, s in enumerate(w):
            E = L if j == start else A
            T = times(times(G[j], (1, s, -s, 1)), inv(G[j]))
            F = times(times(G[j], E), inv(G[(j + 1) % 6]))
            if broken and j == start:
                F = times(G[j], E)
            for x, y in product(range(2), repeat=2):
                C[2 * j + x][2 * j + y] = T[2 * x + y]
                C[2 * j + x][(2 * j + 2) % 12 + y] = -F[2 * x + y]
        result.append(det(C))
    return result


def run(times=None, inputs=None):
    R = (1, 0, 0, -1)
    examples = []
    for L in (I, MARK, R):
        D, _ = readings(L)
        yes, bad = [
            list(zip(*(boards(L, j, broken) for j in range(6)), strict=True))
            for broken in (False, True)
        ]
        assert D == [list(v) for v in yes]
        examples.append([controls(L), bad])
    return {"controls": examples, "profiles": census()}
