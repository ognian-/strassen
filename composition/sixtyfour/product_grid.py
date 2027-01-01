"""Unique sums on the split phase grid, and the limit of that test."""

from collections import Counter
from itertools import combinations_with_replacement, permutations, product

from ..lxii_hodge.verify import chi, parts
from ._write import emit

GRID = [(r, s, r * s % 3) for r, s in product(range(3), repeat=2)]
ENDPOINT = [(i, j) for i in range(3) for j in range(3, 6)]


def plus(a, b):
    return tuple((i + j) % 3 for i, j in zip(a, b, strict=True))


def dot(a, b):
    return sum(i * j for i, j in zip(a, b, strict=True)) % 3


def sums(weights):
    return Counter(plus(p, q) for p, q in combinations_with_replacement(weights, 2))


def triple(p):
    r, s, _ = p
    return (-(r + s) % 3, (s - r) % 3)


def normal(p):
    return (-p[1] % 3, -p[0] % 3, 1)


def run():
    freq = sums(GRID)
    for p, q in combinations_with_replacement(GRID, 2):
        hit = p[0] != q[0] and p[1] != q[1]
        assert hit == (freq[plus(p, q)] == 1)
        assert hit == (p != q and dot(normal(p), p) != dot(normal(p), q))
        assert hit == (
            p != q and any(a == b for a, b in zip(triple(p), triple(q), strict=True))
        )
    basis = [(0, 0, 0), (1, 0, 0), (0, 1, 0)]
    points = list(product(range(3), repeat=3))
    assert len({tuple(dot(normal(p), x) for p in basis) for x in points}) == 27
    latin = []
    for lines in product(permutations(range(3)), repeat=3):
        if any(len({r[i] for r in lines}) < 3 for i in range(3)):
            continue
        coords = [
            k
            for k in (0, 1)
            if all(
                lines[triple(p)[0]][triple(p)[1]] == lines[triple(q)[0]][triple(q)[1]]
                for p, q in combinations_with_replacement(GRID, 2)
                if p[k] == q[k]
            )
        ]
        assert len(coords) == 1
        latin.append(coords[0])
    full = sums([chi(x)[:4] for x in parts(2)])
    assert 1 not in full.values()
    return {
        "rulings": [[p, triple(p), normal(p)] for p in GRID],
        "generators": [normal(p) for p in basis],
        "pair_counts": sorted(Counter(freq.values()).items()),
        "Latin_directions": sorted(Counter(latin).items()),
        "full_pair_counts": sorted(Counter(full.values()).items()),
    }


if __name__ == "__main__":
    emit(run)
