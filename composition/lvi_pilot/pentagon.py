"""Reassociation signs on a pentagon with one hidden octonion grade."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise, product

from .transport import A, B, C, E, mul

G = range(8)


def table():
    alpha = {}
    for i, j in product(G, repeat=2):
        u = mul(E[i], E[j])
        alpha[i, j] = u[i ^ j]
        assert abs(u[i ^ j]) == sum(map(abs, u)) == 1
    return alpha


def independent(a, b, c):
    return int(len({0, a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c}) == 8)


def signs(t, x, b, c, d):
    return (
        t[x, b] * t[x ^ b, c] * t[x ^ b ^ c, d],
        t[b, c] * t[x, b ^ c] * t[x ^ b ^ c, d],
        t[b, c] * t[b ^ c, d] * t[x, b ^ c ^ d],
        t[c, d] * t[b, c ^ d] * t[x, b ^ c ^ d],
        t[x, b] * t[c, d] * t[x ^ b, c ^ d],
    )


def code(t, b, c, d):
    out = []
    for x in G:
        v = signs(t, x, b, c, d)
        bits = tuple(int(a != z) for a, z in pairwise(v + v[:1]))
        assert bits == (
            independent(x, b, c),
            independent(x, b ^ c, d),
            independent(b, c, d),
            independent(x, b, c ^ d),
            independent(x ^ b, c, d),
        )
        assert sum(bits) % 2 == 0
        out.append(bits)
    return out


def walks(start, steps):
    if not steps:
        yield (start,)
    else:
        for delta in (1, -1):
            for tail in walks((start + delta) % 5, steps - 1):
                yield (start, *tail)


def shortest(words, starts, distance, closed):
    # A reversal repeats the comparison on the same undirected edge.
    supports = {
        tuple(i for i in range(5) if a[i] != b[i]) for a, b in combinations(words, 2)
    }
    for length in range(9):
        for start in starts:
            for path in walks(start, length):
                if closed and path[-1] != start:
                    continue
                count = [0] * 5
                for a, b in pairwise(path):
                    count[a if b == (a + 1) % 5 else b] += 1
                if all(sum(count[i] for i in s) >= distance for s in supports):
                    return list(path)
    raise AssertionError("no walk")


def adaptive_lie(words):
    """Minimum worst-case cost with one false sign and adaptive rotations."""
    yes = [sum(w[j] << x for x, w in enumerate(words)) for j in range(5)]

    @cache
    def feasible(i, clean, spent, t, home):
        if not (clean | spent):
            return True
        if home and min(i, 5 - i) > t:
            return False
        if (clean | spent).bit_count() == 1:
            return True
        if t == 0:
            return False
        for j, k in (((i + 1) % 5, i), ((i - 1) % 5, (i - 1) % 5)):
            if all(
                feasible(j, clean & a, (spent & a) | (clean & ~a), t - 1, home)
                for a in (yes[k], ~yes[k])
            ):
                return True
        return False

    cost = [
        next(t for t in range(9) if feasible(i, 255, 0, t, False)) for i in range(5)
    ]
    home = next(t for t in range(9) if feasible(0, 255, 0, t, True))
    feasible.cache_clear()
    return [min(cost), cost[0], home]


def monomials(t):
    """Signed permutations fixing the unit and respecting every basis product."""
    out = set()
    for a, b, c in product(G, repeat=3):
        if not independent(a, b, c):
            continue
        p = [0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c]
        for s, u, v in product((1, -1), repeat=3):
            e = [1, s, u, 0, v, 0, 0, 0]
            for i, j in ((1, 2), (1, 4), (2, 4), (3, 4)):
                e[i ^ j] = t[i, j] * e[i] * e[j] * t[p[i], p[j]]
            assert all(
                t[i, j] * e[i ^ j] == e[i] * e[j] * t[p[i], p[j]]
                for i, j in product(G, repeat=2)
            )
            out.add(tuple(p[i] * e[i] for i in range(1, 8)))
    return out


def run():
    t = table()
    counts = Counter(len(set(code(t, *g))) for g in product(G, repeat=3))
    assert counts == {1: 50, 2: 294, 8: 168}
    assert signs(t, 1, 2, 4, 0) == (1, -1, -1, -1, 1)
    words = code(t, 1, 2, 4)
    routes = {}
    for distance, expected in enumerate(((3, 4, 5), (4, 5, 5), (7, 7, 8)), 1):
        paths = [
            shortest(words, starts, distance, closed)
            for starts, closed in [(range(5), False), ([0], False), ([0], True)]
        ]
        assert tuple(len(p) - 1 for p in paths) == expected
        routes[str(distance)] = dict(
            zip(("free", "root", "return"), paths, strict=True)
        )
    adaptive = adaptive_lie(words)
    assert adaptive == [7, 7, 8]
    signed = monomials(t)
    assert len(signed) == 1344 and {A, B, C} <= signed
    return {
        "anchor_counts_by_distinct_replies": {
            str(k): v for k, v in sorted(counts.items())
        },
        "negative_bits": list(map(list, words)),
        "walks_by_minimum_distance": routes,
        "adaptive_one_wrong_sign": adaptive,
        "signed_automorphisms": len(signed),
    }
