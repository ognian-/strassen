"""Geometry of a rank-two residual in the five-term plane."""

from itertools import combinations, product

import sympy as sp


def audit(points):
    A = sp.Matrix.hstack(*map(sp.Matrix, points))
    assert A.rank() == 3
    assert all(
        A[:, list(I)].rank() + A[:, [j for j in range(5) if j not in I]].rank() > 3
        for n in (1, 2)
        for I in combinations(range(5), n)
    )
    R = sp.Matrix([[a * a, b * b, c * c, a * b, b * c, a * c] for a, b, c in points])
    assert all(a * c == b * b for a, b, c in points)
    y = A * sp.ones(5, 1)
    assert y[0] * y[2] != y[1] ** 2
    z = [b for b in product((0, 1), repeat=5) if A * sp.Matrix(b) == sp.zeros(3, 1)]
    return [points, R.rank(), list(map(int, y)), z]


def run(times, inputs):
    conic = [(1, j, j * j) for j in range(5)]
    rows = [audit(conic), audit([conic[0], (-1, 0, 0), *conic[2:]])]
    # Two distinct balanced flips in the plane would have to be disjoint
    # or share a coordinate. Collect the support sizes of their three parts.
    V = [set(p) for p in combinations(range(5), 2)]
    from collections import Counter

    counts = Counter()
    for a, b in combinations(V, 2):
        counts[len(a - b), len(b - a), len(a & b), 5 - len(a | b)] += 1
    # Zero contrast is intrinsic to the target, independent of the chosen row probes.
    # A two-coordinate weighted annihilator of an unbalanced triple.
    triple = []
    for w in product((1, 2, 3), repeat=3):
        for t in product((0, 1), repeat=3):
            f = [w[j] * t[i] - w[i] * t[j] for i, j in combinations(range(3), 2)]
            if any(f):
                triple.append(
                    [
                        w,
                        t,
                        f,
                        any(
                            a and w[i] == w[j]
                            for a, (i, j) in zip(f, combinations(range(3), 2))
                        ),
                    ]
                )
    support = []
    for sizes in [(1, 2), (1, 3), (2, 3), (1, 2, 3)]:
        # Distinct centres 0,-1 on every block. Unequal kernel dimensions.
        blocks = []
        for h in sizes:
            # One block, h independent columns per level, mixed by an invertible shear.
            D = sp.diag(*[j for j in (1, 2, 3) for _ in range(h)])
            K = sp.Matrix.vstack(sp.eye(h), sp.eye(h), sp.eye(h))
            V = sp.Matrix.hstack(*((D + j * sp.eye(3 * h)).inv() * K for j in (0, 1)))
            B = V.row_join(K)
            assert B.det()
            U = B.inv()[: 2 * h, :]
            N = U * D * V
            assert U * V == sp.eye(2 * h)
            blocks.append(
                [h, 3 * h, *[2 * h - (N + j * sp.eye(2 * h)).rank() for j in (0, 1)]]
            )
        support.append(blocks)
    return {
        "conics": rows,
        "flips": sorted(counts.items()),
        "triple": triple,
        "blocks": support,
    }
