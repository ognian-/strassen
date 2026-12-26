"""Replay each actual integer edit. Independently XOR the negative cell certificates."""

from collections import Counter

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._heights import expand
from ._paired import canonical, check, height, sampled


def obstruction(F, cells):
    """At each factor position, check even usage including the two unpriced signs."""
    hit = Counter()
    rhs = 0
    for cell in cells:
        n = 0
        for r, t in enumerate(F):
            if all(x[j] % 2 for j, x in zip(cell, t, strict=True)):
                n += 1
                for l, j in enumerate(cell):
                    hit[r, l, j] += 1
        rhs += n // 2
    assert rhs % 2 and all(r % 2 == 0 for r in hit.values())


def separated(c, F):
    """Recognize the canonical signed list after only monomial actions."""
    h = len(c)
    E = canonical(c)
    # Summed triple at its opposite bit identifies the intact monomial.
    X = np.zeros((h, h), dtype=int)
    for k in range(h):
        v = c[k]
        i, j = 1 - v // 2, 1 - v % 2
        for s, b, w in F:
            if int(np.count_nonzero(s)) == 3 and not s[v]:
                X[:, k] += (
                    s[2 * i + j]
                    * b[2 * j * h + k]
                    * w[(2 * i + 1) * h : (2 * i + 2) * h]
                )
    assert np.array_equal(X.T @ X, np.eye(h))

    def row(s, b, w):
        t = np.outer(w, b)
        return tuple(s), tuple(t.flat)

    def back(x):
        y = x.reshape(2, 2, h).copy()
        y[:, 1] = y[:, 1] @ X
        return y.ravel()

    assert sorted(row(s, back(b), back(w)) for s, b, w in F) == sorted(
        row(*t) for t in E
    )


def replay(c, F, path, peak):
    T = evaluation(canonical(c))
    h = len(c)
    bill = [0] * 4
    for a, i, j, z in path:
        assert i != j and z in (1, -1)
        if a == 0:
            assert 0 <= i < h and 0 <= j < h
            for s, b, w in F:
                for k in (h, 3 * h):
                    bill[2] += int(w[k + j] != 0) + int(b[k + i] != 0)
                    w[k + i] += z * w[k + j]
                    b[k + j] -= z * b[k + i]
        else:
            assert a == 1 and 0 <= i < len(F) and 0 <= j < len(F)
            assert np.array_equal(F[i][0], F[j][0])
            bill[3] += int(np.count_nonzero(F[j][2]) + np.count_nonzero(F[i][1]))
            F[i][2][:] += z * F[j][2]
            F[j][1][:] -= z * F[i][1]
        bill[a] += 1
        assert height(F) <= peak and np.array_equal(evaluation(F), T)
    separated(c, F)
    return bill


def run(times, inputs):
    S = get("signheight", inputs)
    H = get("heightpaths", inputs)
    costs = []
    checks = 0
    for (c, G, L, R), s, p in zip(sampled(), S["records"], H["records"], strict=True):
        if "cells" in s:
            obstruction(G, s["cells"])
        F = expand((s if "list" in s else p)["list"], len(c))
        check(c, F, G)
        peak = 1 + int("cells" in s)
        assert height(F) == peak
        checks += len(p["path"])
        costs.append(replay(c, F, p["path"], peak))
    return {"updates": checks, "costs": costs}
