"""Redundant integral measurements of a dual quadric and three cone differences."""

from itertools import combinations
from math import gcd

from sympy import ZZ, Matrix, eye, ones
from sympy.matrices.normalforms import smith_normal_form

from .calibrations import save

PAIRS = tuple(combinations(range(8), 2))
FACES = (
    (1, 2, 4),
    (4, 8, 16),
    (16, 32, 64),
    (64, 128, 9),
    (73, 34, 144),
    (28, 33, 194),
    (33, 10, 84),
)


def circuit():
    # The masks in each triple give disjoint blocks of coordinates.
    weights = {}
    for i, (a, b, c) in enumerate(FACES):
        assert a + b + c == (a | b | c)
        factor = -weights.pop(a) if i else 1
        for mask in [b, c, a + b + c] if i else [a, b, c, a + b + c]:
            assert mask not in weights
            weights[mask] = factor
        for mask in [a + b, a + c, b + c]:
            assert mask not in weights
            weights[mask] = -factor
    return weights


def parity_panel():
    out = []
    for i in range(3):
        v = [1] * 8
        v[i] = 0
        # Omit one and negate three. Each site is positive at least once.
        for j in ((1, 2, 3), (4, 5, 6), (0, 3, 7))[i]:
            v[j] = -1
        out.append(v)
    return out


def repair(extra):
    W = Matrix(
        [
            [x * (2 * x - sum(v)) for x in v] + [v[i] * v[j] for i, j in PAIRS]
            for v in extra
        ]
    )
    return [2 * gcd(*(int(x) for x in W.col(k))) for k in range(W.cols)]


def cone():
    planes = [[0, 0, 0], [1, 1, 1], [0, 2, 2], [3, 3, 3]]
    counts = [
        sum(x == y for x, y in zip(a, b, strict=True))
        for a in planes[:2]
        for b in planes[2:]
    ]
    assert counts == [1, 0, 0, 0]
    gram = ones(4) - 4 * eye(4)
    signs = gram * Matrix([1, 0, 1, 0])
    smith = smith_normal_form(gram[:3, :3], domain=ZZ)
    return {
        "tags": planes,
        "shared": counts,
        "gram": gram.tolist(),
        "alternating": list(signs),
        "smith": list(smith.diagonal()),
    }


def run():
    plus = [1] * 8
    split = [1, -1] * 4
    extras = parity_panel()
    prices = {
        name: repair(x)
        for name, x in (("ones", [plus]), ("balanced", [split]), ("triple", extras))
    }
    assert max(prices["ones"]) == 12 and max(prices["balanced"]) == 4
    assert min(prices["triple"]) == max(prices["triple"]) == 2
    W = circuit()
    assert len(W) == 37
    V = [[(mask >> i) & 1 for i in range(8)] for mask in W]
    M = Matrix([v + [v[i] * v[j] for i, j in PAIRS] for v in V])
    assert Matrix(list(W.values())).T * M == Matrix.zeros(1, 36)
    det = int(M[:-1, :].det(method="domain-ge"))
    assert abs(det) == 1
    C = cone()
    return {
        "prices": prices,
        "extras": extras,
        "blocks": FACES,
        "relation": [[k, v] for k, v in W.items()],
        "minor": det,
        "cone": {
            k: [list(map(int, y)) if type(y) is list else int(y) for y in row]
            for k, row in C.items()
        },
    }


if __name__ == "__main__":
    save(run())
