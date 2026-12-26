"""Separate early and late expiry at the last two dates with two adjustable prices."""

from itertools import product

from ._seams import instances
from .sparekeys import prices


def run(times, inputs):
    data = []
    U = 12
    grid = (-1, 0, 1, 5, 6, 7, 11, 12, 13)
    for start, shapes, A, _ in instances(times, inputs):
        assert len(set(A.T[0].values()) & set(A.T[1].values())) == 6
        logs = []
        for shape in sorted(set(shapes)):
            V = []
            f = bool(shape[6])
            for a, r in product(grid, grid):
                P = list(prices(shape, a, U))
                # Both return-to-A switches have two preceding dates on B.
                P[6 if f else 5] = 2 * U + r
                P = tuple(P)
                for q in (None, P[0]):
                    D = A.direct(shape, P, U, U, q, "early", 2)
                    R = A.direct(shape, P, U, U, q, "all", 2)

                    def peak(x):
                        return min(max(0, x), U)

                    expected = (6 * U + 2 * peak(r)) if f else 11 * U
                    late = 11 * U + 2 * peak(a) * int(q is not None)
                    assert D[0] == R[0] and D[1] == R[1] == R[2] == R[0] + late
                    assert D[2] == R[2] + expected, (shape, a, r, q, D, R, expected)
                    V.append((a, r, int(q is not None), R[0], late, expected))
            logs.append([shape, V])
        data.append([start, logs])
    return {"unit": U, "grid": grid, "data": data}
