"""Classify actual violating corners separately from bounding boxes."""

from fractions import Fraction as F
from itertools import product

from ..fifty.geometry import boundary, bounds, box, square
from ..fortyfive.pilots.verify import corners, cross
from .common import old


def run(times, inputs):
    log = []
    for A, n, u, _ in old("geometry"):
        T = [boundary(F(x, 10**8)) for x in u]
        edges = list(zip(T, T[1:] + T[:1]))

        def test(m, r, T=T, edges=edges):
            for x in square(m, r):
                for j, (a, b) in enumerate(edges):
                    z = max(cross(a, b, t) for t in corners(box(x)))
                    if z < 0:
                        return [list(map(str, x)), j, str(z)]

        history = []
        for w in range(1, 65):
            bad = next(
                (
                    v
                    for a, b in product([A[0], A[0] + w], [n, n + w])
                    if (v := test(a, b))
                ),
                None,
            )
            if bad:
                break

            def prove(a, b, h, level, T=T, edges=edges):
                pts = bounds([a, a + h], [b, b + h])
                if all(
                    all(cross(x, y, p) > 0 for p in corners(q))
                    for x, y in edges
                    for q in pts
                ):
                    return 1
                if level == 9:
                    return -(10**7)
                return sum(
                    prove(a + i * h / 2, b + j * h / 2, h / 2, level + 1)
                    for i, j in product((0, 1), repeat=2)
                )

            history.append(prove(F(A[0]), F(n), F(w), 0))
        log.append([A, n, u, history, bad])
    return log
