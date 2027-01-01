"""Physical realizations and reverse interventions on five binary count circles."""

from collections import Counter
from itertools import product

from ._write import emit
from .tori import GROUP, I, R

F = (0, 2, 8, 8, 0, 2, 8, 8)
G = (0, 6, 14, 14, 0, 6, 14, 14)


def signmenu(weights, phase):
    n = sum(weights)
    values = range(9) if phase else R
    masks = []
    for s in product((1, -1), repeat=8):
        mask = 0
        for c in values:
            y = sum(
                w * t * (1 if i >= c else -1)
                for i, (w, t) in enumerate(zip(weights, s))
            )
            if 4 * (y if phase else abs(y)) >= 3 * n:
                mask |= 1 << c
        masks.append(mask)
    return sorted(
        u for u in set(masks) if not any((u | v) == v and u != v for v in masks)
    )


def distance(a, b):
    return min((a - b) % 8, (b - a) % 8)


def spot(p, j):
    s, h = GROUP[p]
    return (3 * s * j + h) % 8


def centers(f, g):
    return [(x, spot(f[z], x), z, spot(g[x], z)) for x, z in product(R, repeat=2)]


def inverse(a):
    assert sum(a) % 3 == 0
    return tuple(sum(a[(i + t) % 8] for t in (1, 4, 7)) - sum(a) // 3 for i in R)


def reconstructed(f, g):
    c = centers(f, g)
    stats = []
    for j in range(4):
        rows = [
            Counter(u[:j] + u[j + 1 :] for u in c if distance(u[j], i) <= 1) for i in R
        ]
        assert all(sum(r.values()) == 24 for r in rows)
        seen = set()
        for i, r in enumerate(rows):
            assert (
                len(
                    {
                        tuple((p + q) % 8 for p, q in zip(x, y))
                        for x in r
                        for y in product(I, repeat=3)
                    }
                )
                == 512
            )
            for x in r:
                back = inverse([q[x] for q in rows])
                assert set(back) <= {0, 1}
                seen.update(x[:j] + (t,) + x[j:] for t, v in enumerate(back) if v)
        assert seen == set(c)
        stats.append([sum(bool(u) for u in rows[i].values()) for i in R])
    peaks = [
        max(Counter((a[j] - 3 * e * a[i]) % 8 for a in c).values())
        for i in range(4)
        for j in range(i + 1, 4)
        for e in (1, -1)
    ]
    return [f, g, stats, peaks]


def schedule(n, a, m, b, k):
    v = k * b // m
    return [(i * n // k, (i * v * m // k) % m) for i in range(k)]


def shifts():
    # One 8-circle and the zigzag of length 16 for lag zero or one.
    def decode(v):
        return v // 2, (v + 1) // 2 % 8

    bases = schedule(8, 3, 16, 5, 11)
    plans = [((x + 1) % 8, *decode((z + 2) % 16)) for x, z in bases]
    for x, z in product(R, range(16)):
        assert any(
            max(distance(a, b) for a, b in zip((x, *decode(z)), p)) <= 1 for p in plans
        )
    peak = [
        max(
            sum(max(distance(t, u), distance(t + s, v)) <= 1 for t in R for s in (0, k))
            for u, v in product(R, repeat=2)
        )
        for k in range(1, 5)
    ]
    for s in range(3):
        for t in R:
            assert any(
                max(distance(t, u), distance(t + s, u + 1)) <= 1 for u in (0, 2, 4, 6)
            )
    # Opposite maps. Every four separated pairs give four disjoint charges.
    checks = []
    for s, B in [
        (0, [(2, 2), (2, 6), (6, 2), (6, 6)]),
        (1, [(0, 0), (3, 3), (3, 6), (6, 3)]),
    ]:
        assert all(y in {x, (s - x) % 8} for x, y in B)
        assert all(
            sum(max(distance(a, x), distance(b, y)) <= 1 for x, y in B) <= 1
            for a, b in product(R, repeat=2)
        )
        checks.append(B)
    return [plans, peak, checks]


def run():
    return {
        "reconstruction": reconstructed(F, G),
        "controls": [
            signmenu([1] * 8, False),
            signmenu([1] * 8, True),
            signmenu([1, 3] * 4, False),
        ],
        "common": shifts(),
        "maxima": [[n, 8 * (n - 168)] for n in range(171, 177)],
    }


if __name__ == "__main__":
    emit(run)
