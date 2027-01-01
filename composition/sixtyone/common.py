"""Support and simultaneous purchases after a choice of paired planes."""

import math
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from ._write import emit


def pairing(x, y, d):
    r = sum(a == b for a, b in zip(x, y, strict=True))
    return (1 - (1 - d) ** r) // d


def test(d, p):
    A = [(range(1, d) if w else (0,)) for w in (0, 1)]
    grid = list(product(range(d), repeat=p + 1))
    base = grid[0]
    single = grid[1:d]
    a = pairing(base, base, d)
    r = pairing(base, single[0], d)
    assert a * d - 1 == -((1 - d) ** (p + 1))
    assert a != r and d * r != 1
    assert all(sum(pairing(x, t, d) for t in grid[:d]) == 1 for x in grid)
    h = []
    for mask in product((0, 1), repeat=p + 1):
        m = sum(mask)
        B = list(product(*(A[j] for j in mask)))
        c = (len(B) - (-1) ** m) // d
        assert d * c + (-1) ** m == len(B)
        for x in grid:
            assert sum(pairing(x, t, d) for t in B) == c + (-1) ** m * pairing(
                x, base, d
            )
        if m == 1:
            assert all(pairing(t, base, d) == r for t in B)
        n = len(B)
        determinant = Fraction(1, d) ** n
        for bit in mask:
            z = d - 1 if bit else 1
            determinant *= (d ** (z - 1) * (d - z)) ** (n // z)
        assert determinant > 0
        h.append([mask, n, c, str(determinant)])
    return {"branches": h, "neighbor": r, "square": a, "supply": [d - 1, 1, d]}


def census(d, p):
    # Independent check of which size-d supplies through the marked plane
    # are even candidates for an ambient correction.
    base = (0,) * (p + 1)
    words = [x for x in product(range(d), repeat=p + 1) if x != base]
    hist = Counter()
    for chosen in combinations(words, d - 1):
        if any(
            sum(a != b for a, b in zip(x, y, strict=True)) > 1
            for x, y in combinations((base, *chosen), 2)
        ):
            continue
        axis = next(i for i, t in enumerate(chosen[0]) if t)
        hist[axis] += 1
    assert hist == Counter(range(p + 1))
    return [math.comb(len(words), d - 1), hist]


def run():
    return {
        "cases": {str(t): test(*t) for t in [(4, 2), (4, 3), (7, 2)]},
        "controls": {str(t): census(*t) for t in [(3, 2), (4, 1), (4, 2)]},
    }


if __name__ == "__main__":
    emit(run)
