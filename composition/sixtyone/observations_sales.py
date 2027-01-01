"""Both arbitrary sale discounts and compulsory games in units of one quarter."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product

from ..sixty.observations_late import finite, offers, ordinary_bound, past
from .observations import emit

P = (1, 4, 2)
R = (0, 2, 4)
Q5 = (1, 4, 5)
R5 = (0, 5, 4)
DIRECT = [P, R, Q5, R5]


def lines(ops):
    # Max of the three cycles at multiplier l, evaluated at every kink.
    lines = set()
    for (a, b), (c, d) in product(*ops):
        for l in {0, d - a, b + c - 2 * a, 2 * d - b - c}:
            if l >= 0:
                lines.add((max(2 * a, 2 * (d - l), b + c - l), 2 * l))
    return sorted(lines)


def expected(p, r, H):
    s = min(r, 18 + H)
    return [
        (0, 2 * (p + 18)),
        (0, 2 * (p + s)),
        (2 * H, 2 * (20 + s - 2 * H)),
        (min(p, 20) + s, 0),
    ]


def compare(F, G):
    for L, J in [(F, G), (G, F)]:
        for a, b in L:
            # Is this line strictly below the entire other family?
            left = Q(-1)
            right = Q(2)
            for x, y in J:
                if b == y:
                    if a >= x:
                        break
                elif b > y:
                    right = min(right, Q(x - a, b - y))
                else:
                    left = max(left, Q(x - a, b - y))
                if right <= 0 or left >= 1 or right <= left:
                    break
            else:
                raise AssertionError((F, G, (a, b), left, right))


def run():
    data = past(54, "offers")
    D = [[2 * x for x in row] for row in data["early"]]
    L = [[[4 * x for x in row] for row in K] for K in data["late"]]
    entries = [
        (i, u, v) for i, v in [(0, 4), (1, 2), (1, 5)] for u in range(15) if u != v
    ]
    seen = Counter()
    samples = []

    @cache
    def audit(H, ops, other, p, r, q, w):
        F = expected(p, r, H)
        compare(lines(ops), F)
        locked = min(max(2 * a, 2 * d, b + c) for (a, b), (c, d) in product(*other))
        assert min(40, locked) == min(40, q + w)
        T = finite(ops, 16)
        U = finite(other, 16)
        if p >= 20 + (2 if H else 0) and r >= 18 + H:
            for n, row in enumerate(T, 1):
                assert all(z == ordinary_bound(n, l, p, H) for l, z in enumerate(row))
        for n, row in enumerate(T, 1):
            for l, z in enumerate(row):
                optimum = min(a * n + b * l for a, b in F)
                assert abs(2 * z[0] - optimum) <= 120
            if q + w < 40:
                assert max(abs(2 * t - (q + w) * n) for t in U[n - 1][-1]) <= 80
        return F, locked, T[-1], U[-1][-1]

    def trial(H, quotes):
        def read(j):
            a, x, y = j
            return L[a][x][y]

        back = [read(j) for j, k in quotes]
        for (i, u, v), k in quotes:
            assert 0 <= k <= L[i][u][v]
            L[i][u][v] = k
        p, r, q, w = map(read, DIRECT)
        ops, other = (tuple(map(tuple, offers(D, L, lock, not H))) for lock in (5, 2))
        F, Y, V, Z = audit(H, ops, other, p, r, q, w)
        s = min(p, 20) + min(r, 18 + H)
        for ((i, u, v), k), x in zip(quotes, back, strict=True):
            L[i][u][v] = x
        if Y < s:
            assert q + w == Y
            return "switch", [ops, other, F, Y, V, Z]
        return ("tie" if Y == s else "retain"), [ops, other, F, Y, V, Z]

    for H in (0, 2):
        for j, k in combinations(entries, 2):
            c, t = trial(H, [(j, 0), (k, 0)])
            seen[H, c] += 1
        for j in entries:
            c, t = trial(H, [(j, 0)])
            if j in DIRECT:
                samples.append([H, [j], 0, c, t])
        for a, b in [
            (0, 0),
            (24, 12),
            (24, 24),
            (52, 12),
            (8, 23),
            (10, 22),
            (13, 24),
            (16, 24),
            (15, 24),
            (17, 21),
            (18, 21),
            (20, 21),
            (22, 18),
            (26, 16),
        ]:
            j = Q5
            k = R5
            c, t = trial(H, [(j, a), (k, b)])
            samples.append([H, [j, k], [a, b], c, t])
        for a, b in [(0, 0), (2, 9), (9, 2), (21, 19), (30, 14), (33, 29), (36, 32)]:
            c, t = trial(H, [(P, a), (R, b)])
            samples.append([H, [P, R], [a, b], c, t])
    return {
        "pairs": sorted(seen.items()),
        "scale": 4,
        "entries": entries,
        "unique": audit.cache_info().currsize,
        "examples": samples,
    }


if __name__ == "__main__":
    emit(run)
