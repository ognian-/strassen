"""Triality for all block lengths. Classify the geometric weights after orthogonal fusion."""

from collections import Counter
from itertools import combinations_with_replacement, product
from math import prod

from .triality import RING, c, integral, mul, orbit

V, W = (2, 0, 2, 2), (0, 2, 2, -2)
B = ((0, 0, 0, 0), (4, 4, 0, 0), (4, 0, 0, 4), (0, 4, 0, 4))


def rep(k, e, x):
    return orbit((*x[:3], (-1) ** e * x[-1]))[k]


def tr(v):
    return tuple(map(sum, zip(*(RING[(x + 2) % 8] for x in v))))


def dot(u, v):
    return integral(mul(u, v))


def total(*A):
    return tuple(map(sum, zip(*A)))


def measured(x, y, b):
    # Ratios Z, R=YZY^{-1}, B=X Y^2. The normalized scores have the m=1 formulas.
    u, v = tr(x), tr(y)
    assert tr(total(x, y)) == (0, 0)
    d = dot(u, tr(total(x, y, y)))
    l = dot(u, tr(total(b, x))) + 2 * dot(v, tr(total(b, y)))
    t = 2 * c(b) + l * integral(tr(total(b, x, y)))
    p = prod(dot(u, RING[i % 8]) + 2 * dot(v, RING[j % 8]) for i, j in zip(x, y))
    return d, t, p


def measurements():
    out = []
    for k, e in product(range(3), range(2)):

        def part(v, k=k, e=e):
            return rep(k, e, v)

        row = []
        for b in B:
            values = set()
            for a, h in product([0, 4], repeat=2):

                def change(w, v):
                    return tuple(j + v for j in part(w))

                values.add(measured(change(V, a), change(W, a), change(b, h)))
            assert len(values) == 1
            row.append(values.pop())
        out.append(row)
    projected = {}
    for k, e, i in product(range(3), range(2), range(4)):
        v = out[2 * k + e][i]
        proj = out[2 * ((-k) % 3) + (1 - e)][i]
        assert proj == (v[0], v[1], -v[2])
        projected[k, e, i] = v
    assert len(set(projected.values())) == 24
    assert len({64 * d + t for d, t, p in projected.values()}) == 12
    assert all(abs(64 * d + t) < 1024 for d, t, p in projected.values())
    return out


def weights():
    # Simultaneous eigenvalues of Z and R with positive lift traces.
    alphabet = list(product([1, 3], [1, 3, 5, 7]))
    w = list(combinations_with_replacement(alphabet, 4))
    sizes = [len(w)]
    for j in (0, 1):
        w = [v for v in w if tr([a[j] for a in v]) == (0, 2)]
        sizes.append(len(w))
    w = [
        v
        for v in w
        if sorted(min((x + y) % 8, (-x - y) % 8) for x, y in v) == [0, 2, 2, 4]
    ]
    sizes.append(len(w))

    def canonical(x, y):
        return min((x % 8, y % 8), (-x % 8, -y % 8))

    assert set(w) == {
        tuple(sorted(canonical(x, y) for x, y in zip(rep(1, e, V), rep(1, e, W))))
        for e in [0, 1]
    }
    assert all(len(set(v)) == 4 for v in w)
    return {"counts": sizes, "types": w}


def profiles():
    marked = measurements()
    bins = {}
    for m in range(1, 9):
        labels = {}
        for k, e, i in product(range(3), range(2), range(4)):
            d, t, p = marked[2 * k + e][i]
            value = 64 * d + t + (1024 * (m**4 * p) ** m if m % 2 else 0)
            spherical = (k if m % 2 else min(k, (-k) % 3), min(i, 2))
            if value in labels:
                assert labels[value] == spherical
            labels[value] = spherical
        counts = Counter(labels.values())
        row = [counts[key] for key in sorted(counts)]
        assert row == ([2, 2, 4] * 3 if m % 2 else [1, 1, 2, 2, 2, 4])
        bins[m] = {"joint": len(labels), "spherical_fibres": row}
    return bins


def run():
    return {"weights": weights(), "tests": measurements(), "profiles": profiles()}
