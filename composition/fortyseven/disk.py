"""Blind missing-corner prediction on a triangulated disk."""

from math import sqrt

from .common import get
from .curvature import disk


def interpolate(b, r, x):
    # Cotangent stiffness on four tangent triangles with lumped mass.
    W = [[0.0] * 5 for _ in range(5)]
    mass = [0.0] * 5
    radii = b + [r]
    for i in range(4):
        t = [i, (i + 1) % 4, 4]
        lengths = [radii[t[(j + 1) % 3]] + radii[t[(j + 2) % 3]] for j in range(3)]
        p = sum(lengths) / 2
        area = sqrt(p * (p - lengths[0]) * (p - lengths[1]) * (p - lengths[2]))
        for j, k in enumerate(t):
            mass[k] += area / 3
            a, c, d = lengths[j:] + lengths[:j]
            w = (c * c + d * d - a * a) / (8 * area)
            u, v = t[(j + 1) % 3], t[(j + 2) % 3]
            W[u][v] += w
            W[v][u] += w
    K = [
        [(sum(row) if i == j else -v) / mass[i] for j, v in enumerate(row)]
        for i, row in enumerate(W)
    ]
    # Unknowns 2 and 4 have zero Laplacian. Fix 0,1,3 at their
    # observed values. Retain signed cotangents on the boundary.
    A, B = [-sum(K[i][j] * x[j] for j in (0, 1, 3)) for i in (2, 4)]
    a, c = K[2][2], K[2][4]
    d, e = K[4][2], K[4][4]
    assert a * e > c * d
    z, h = (A * e - c * B) / (a * e - c * d), (a * B - A * d) / (a * e - c * d)
    v = [x[0], x[1], z, x[3], h]
    assert all(abs(sum(u * w for u, w in zip(K[i], v))) < 1e-10 for i in (2, 4))
    return z


def run(times, inputs):
    log = []
    for addr, _, _, common, a, b, c, h in get("rdic", inputs)["squares"]:
        base = 34
        additive = a[1] + b[1] - base
        known = [base, a[1], additive, b[1]]
        preds = [additive, additive - 2 * len(common), (a[1] + b[1]) / 2]
        for q in ([34] * 4, known):
            steps = disk(q)
            for i in (0, -1):
                preds.append(interpolate([x / 34 for x in q], steps[i][0], known))
        log.append([addr, c[1], preds])
    return dict(
        rows=log, errors=[sum(abs(y - p[j]) for x, y, p in log) for j in range(7)]
    )
