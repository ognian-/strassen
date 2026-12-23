"""Regge defect flow on the XLVII disk family and an independent smooth chart."""

import json
from math import pi, sin, asin, log, exp, sqrt
from ..frontier import ROOT


def star(boundary, u):
    if len(boundary) < 3 or min(boundary) <= 0:
        raise ValueError("positive fan radii required")
    r = exp(u)
    K, slope = 2 * pi, 0
    for x, y in zip(boundary, boundary[1:] + boundary[:1]):
        K -= 2 * asin(sqrt(x * y / ((x + r) * (y + r))))
        slope += r * (1 / (x + r) + 1 / (y + r)) * sqrt(x * y / (r * (x + y + r)))
    return K, slope


def evolve(b, steps):
    u = log(sqrt(2) - 1)
    K, L = star(b, u)
    for _ in range(steps):
        u -= K / len(b)
        prev = K
        K, L = star(b, u)
        assert abs(K) <= abs(prev) + 1e-12 and K * prev >= -1e-12 and 0 < L < len(b)
    return u, K


def mesh():
    """Linearize on an asymmetric disk, including the boundary equations."""
    faces = ((0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4))
    radii = [1.0, 1.4, 0.8, 1.3, 0.51, 0.73]

    def angles(r):
        result = [pi] * 4 + [2 * pi] * 2
        for tri in faces:
            for i in tri:
                x, y = [r[j] for j in tri if j != i]
                result[i] -= 2 * asin(sqrt(x * y / ((x + r[i]) * (y + r[i]))))
        return result

    D = [[0.0] * 6 for i in radii]
    for tri in faces:
        a, b, c = [radii[i] for i in tri]
        rho = sqrt(a * b * c / (a + b + c))
        for i, j in zip(tri, tri[1:] + tri[:1]):
            w = rho / (radii[i] + radii[j])
            D[i][j] -= w
            D[j][i] -= w
            D[i][i] += w
            D[j][j] += w
    step = 1e-5
    error = 0.0
    for j in range(6):
        p, q = [
            angles([r * exp(h * (i == j)) for i, r in enumerate(radii)])
            for h in (step, -step)
        ]
        error = max(
            error, max(abs((p[i] - q[i]) / (2 * step) - D[i][j]) for i in range(6))
        )
    det = D[4][4] * D[5][5] - D[4][5] ** 2
    assert error < 1e-8 and det > 0 and max(abs(sum(row)) for row in D) < 1e-12
    assert abs(sum(angles(radii)) - 2 * pi) < 1e-12
    return dict(
        bound=1e-8,
        derivatives=36,
        interior_det=round(det, 8),
        matrix=[[round(z, 8) for z in row] for row in D],
    )


def run():
    stars = json.loads(
        (ROOT.parent / "artifacts/campaign47/curvature.json").read_text()
    )["stars"]
    deltas = []
    for costs, _, start, end in stars:
        b = [c / 34 for c in costs]
        K, L = star(b, log(start[0]))
        assert abs(K - start[1]) < 1e-12
        u, h = evolve(b, 8)
        v, _ = evolve([2 * x for x in b], 120)
        w, _ = evolve(b, 120)
        assert abs(v - w - log(2)) < 1e-12
        deltas.append((abs(h), abs(end[1]), L))
    # A large step can cross the root. At the equal fan the derivative is 8-4 sqrt(2).
    root = log(sqrt(2) - 1)
    u = root + 0.01
    K, L = star([1] * 4, u)
    assert star([1] * 4, u - K)[0] < 0 < K
    for n in (3, 4, 5, 12, 30):
        r = 1 / sin(pi / n) - 1
        assert abs(star([1] * n, log(r))[0]) < 1e-12
    return dict(
        mesh=mesh(),
        stars=len(stars),
        max_eight_steps=[round(max(x), 10) for x in zip(*deltas)][:2],
        slope_range=[round(f(x[2] for x in deltas), 8) for f in (min, max)],
        improvement=sum(a < b - 1e-12 for a, b, _ in deltas),
        overshoot=[round(K, 8), round(star([1] * 4, u - K)[0], 8)],
    )
