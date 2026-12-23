"""Independent failures of local tests, and exact product laws on retained data."""

from itertools import product
from collections import Counter
from .moments import observe, multiply


def walsh(values):
    return [
        sum(x * (-1) ** ((i & k).bit_count()) for i, x in enumerate(values))
        for k in range(len(values))
    ]


def spectrum():
    # Project to parity fibres in two dimensions. Over the integers the inverse has denominator 4.
    def parity(p):
        return [
            sum(c for a, c in p.items() if 2 * (a[0] % 2) + a[1] % 2 == k)
            for k in range(4)
        ]

    for p in ({(0, 0): 3, (1, 1): -1, (2, 1): 4}, {(0, 1): 1, (1, 0): 1}):
        for q in ({(1, 1): 2, (1, 0): 1}, p):
            x, y = map(parity, (p, q))
            z = parity(multiply(p, q))
            assert walsh(z) == [a * b for a, b in zip(walsh(x), walsh(y))]
            assert walsh(walsh(z)) == [4 * a for a in z]
    # A missing incidence, and a blind leading response.
    return dict(
        puncture=walsh([1, 1, 1, 0]),
        cube=walsh([1] * 4),
        mixed=[walsh([3, 3, 3, 3 + d]) for d in (-1, 1)],
        parity=parity({(2, 0): 1}),
        truncated_product=walsh([1, 0, 0, 0]),
    )


def order():
    # Upper unitriangular matrices, stored as their three off-diagonal entries.
    def join(u, v):
        a, b, c = u
        x, y, z = v
        return a + x, b + y, c + z + a * y

    x, y = (1, 0, 0), (0, 1, 0)
    return dict(
        xy=join(x, y),
        yx=join(y, x),
        loop=join(join(join(x, y), (-1, 0, 0)), (0, -1, 0)),
    )


def contexts():
    # P=1+x^2 and Q=2x. Product contexts preserve their first moments.
    # Substitution x -> x+1 changes the point at which the jets are read.
    p, q = {(0,): 1, (2,): 1}, {(1,): 2}

    def k(p):
        return list(observe(p, 1, 1)[(0,)].values()) if p else [0, 0]

    assert k(p) == k(q)
    for coeff in product(range(3), repeat=4):
        r = {(i,): x for i, x in enumerate(coeff)}
        assert k(multiply(p, r)) == k(multiply(q, r))
    return dict(
        same=k(p),
        shift=[k({(0,): 2, (1,): 2, (2,): 1}), k({(0,): 2, (1,): 2})],
        contexts=81,
    )


def run():
    # Oriented faces and mixed differences of all binary two-input laws.
    faces = Counter()
    for a, b, c, d in product(range(2), repeat=4):
        faces[(bool(a and b and c), bool(a and b and c and d))] += 1
    return dict(
        faces=sorted(faces.items()),
        walsh=spectrum(),
        orientation=order(),
        contexts=contexts(),
    )
