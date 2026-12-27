"""Maximum clique on an open bend and a positive extra cost per copy."""

from itertools import product

from ._cornercert import place, verify
from ._ringgraph import bits, charge, colour, largest, physical


def box(r, d):
    L = 2 * r + 1
    # max(y)-max(x)=d. Any clique has height variation at most r.
    return [
        (x, y)
        for x, y in product(
            range(min(-d, 0) + 1 - L, min(-d, 0) + 1),
            range(min(d, 0) + 1 - L, min(d, 0) + 1),
        )
        if max(x, y) >= -r
    ]


def boxes(r):
    limit = (0, 6, 13, 23)[r] if r <= 3 else r * (2 * r + 1) + 1
    proof = []
    for d in range(-r, r + 1):
        pts = box(r, d)
        U = None
        for seam in (False, True):
            _, G = physical([place(x, y, 9 * r + 1, seam) for x, y in pts], r)
            assert U is None or U == G
            U = G
        C = largest(G)
        names = colour(G, C)
        assert charge(G, names) <= limit
        proof.append([d, list(bits(C)), names])
    if r <= 3:
        assert max(len(B) for _, B, _ in proof) == limit
    return proof


def run(times, inputs):
    return {
        "boxes": [boxes(r) for r in range(1, 7)],
        "positive": [verify(r) for r in range(2, 13)],
    }
