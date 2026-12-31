"""Classify the single-input tests on the 49 and the support of interior products."""

from itertools import product

import sympy as sp

from ..fiftyeight.exterior import outer, requested, rotate, sub, vectors


def row(x, n):
    return [x.get(i, 0) for i in range(n)]


def restrictions(S):
    new = [sp.Matrix(4, 4, row(t, 16)) for t in requested(True)]
    old = [sp.Matrix(4, 4, row(outer(x, y), 16)) for x, y in S]
    active = []
    planes = {}
    tests = []
    for mask in range(128):
        factors = []
        for j in (0, 1):
            a = [row(z[j], 4) for i, z in enumerate(S) if (mask >> i) & 1 != j]
            factors.append(
                sp.Matrix(a).nullspace() if a else list(sp.eye(4).columnspace())
            )
        X, Y = factors
        if not X or not Y:
            continue
        mu = []
        for a, b in product(X, Y):
            assert all((a.T * t * b)[0] == 0 for t in old)
            mu.append(sp.Matrix([(a.T * t * b)[0] for t in new]))
        mat = sp.Matrix.hstack(*mu)
        h = mat.rank()
        if not h:
            continue
        assert h == len(mu) and min(len(X), len(Y)) == 1
        active.append([mask, len(X), len(Y), h])
        if h == 2:
            planes[mask] = mat
        tests.append(mat)
    assert sorted(planes) == [18, 36, 47, 72, 93, 115]
    report = []
    for key, mat in planes.items():
        assert all(
            z.reshape(2, 2).det() == 0
            for z in [mat[:, 0], mat[:, 1], mat[:, 0] + mat[:, 1]]
        )
        report.append([key, [list(map(int, mat[:, j])) for j in range(2)]])
    assert all(
        any(mat.row_join(v).rank() == 2 for mat in planes.values()) for v in tests
    )
    assert sp.Matrix.hstack(*planes.values()).rank() == 4
    return active, report, planes


def lamps(S, planes):
    h = sp.Matrix(
        [row(outer(x, y), 16) for x, y in S] + [row(t, 16) for t in requested(True)]
    ).T
    assert h.rank() == 11
    records = []
    for i, (x, y) in enumerate(S):
        u, v = rotate(x, y)
        sub(u, x, 1)
        sub(v, y, 1)
        cross = sp.Matrix(row(outer(u, y), 16)) + sp.Matrix(row(outer(x, v), 16))
        high = sp.Matrix(row(outer(u, v), 16))
        col = []
        for z in (cross, high):
            a = sp.linsolve((h, z))
            q = sp.Matrix(next(iter(a)))
            assert h * q == z
            col.append(q[7:, :])
        images = sp.Matrix.hstack(*col)
        dark = [i for i, m in planes.items() if (m.T * images).is_zero_matrix]
        assert all(t.is_Integer for t in images)
        records.append([i + 1, images.rank(), [list(map(int, z)) for z in col], dark])
    return records


def run(times, inputs):
    S = vectors()
    active, report, planes = restrictions(S)
    lamps0 = lamps(S, planes)
    return {"splits": active, "planes": report, "images": lamps0}
