"""Combine exact scalar bounds and private backup columns on the same calendar."""

from itertools import islice, product
from math import prod
from subprocess import check_output

import numpy as np
from sympy import Matrix

from ..fiftysix import pivots as pv


def bound(G, cap=12):
    """Finite integer coefficient box certified by one nonsingular minor."""
    ids = list(range(429, 435))
    while True:
        M = Matrix(G[:, ids])
        det = abs(int(M.det()))
        B = np.array((M.inv() * det).tolist(), dtype=np.int64)
        assert np.array_equal(B @ G[:, ids], np.eye(6, dtype=int) * det)
        U = abs(B @ G)
        i, j = map(int, np.unravel_index(U.argmax(), U.shape))
        if U[i, j] <= det:
            break
        ids[i] = j
    box = np.minimum(cap, cap * abs(B).sum(axis=0) // det)
    return ids, det, box.tolist()


def every(G, cap=12):
    """Enumerate all signed relations through cap, once up to sign."""
    ids, det, box = bound(G, cap)
    order = np.argsort(-abs(G).sum(axis=0), kind="stable")
    X = G[:, order[:28]]
    rows = product(*(range(-k, k + 1) for k in box))
    count = prod(2 * x + 1 for x in box) // 2
    pending = islice(rows, count)
    out = []
    while m := list(islice(pending, 8192)):
        a = np.array(m, dtype=int)
        a = a[np.max(abs(a @ X), axis=1) <= cap]
        if len(a):
            b = a[np.max(abs(a @ G), axis=1) <= cap]
            out.extend(b.tolist())
    return {"columns": ids, "det": det, "box": box, "half": count}, np.array(
        out, dtype=int
    ).reshape(-1, 6)


def support(U):
    return sum(1 << int(i) for i in np.flatnonzero(U))


def private(G, rows, expensive):
    """A distinct column is a signed unit for one direct supplier and vanishes on all the others."""
    X = abs(rows @ G)
    assert np.all(X <= 12)
    high = support(expensive)
    assert not (X[:, expensive] == 1).any()
    # A primary costing above 12 must be a spare and every cheap direct
    # relation vanishes there. Each direct donor needs its own further spare.
    roots = []
    for row in X:
        if np.any(row[expensive]):
            continue
        u = support(row == 1)
        if u:
            roots.append((u, support(row)))
    roots.sort(key=lambda t: (-t[0].bit_count(), t[0], t[1]))
    m = 6 - high.bit_count()
    if m < 0:
        return {"high": high.bit_count(), "cost": None}
    best = [0] * (m + 1)
    count = [0] * (m + 1)

    def explore(free, taken, already, pos):
        r = len(free)
        count[r] += 1
        best[r] = max(best[r], already.bit_count() - r)
        if r == m:
            return
        for i in range(pos, len(roots)):
            u, q = roots[i]
            v = u & ~taken
            if not v:
                continue
            compatible = [x & ~q for x in free]
            if all(compatible):
                explore(compatible + [v], taken | q, already | u, i + 1)

    explore([], 0, 0, 0)
    return {
        "high": high.bit_count(),
        "roots": len(roots),
        "counts": count,
        "upper": best,
        "cost": 429 - max(best),
    }


def front(exe, G, C):
    text = " ".join(map(str, [*G.flat, *C]))
    groups = [
        list(map(int, t.split()))
        for t in check_output([exe], input=text, text=True).splitlines()
    ]
    coverage = {}
    for loss, price, mix, count, *where in groups:
        q = [price, mix, *where]
        coverage[loss] = min(coverage.get(loss, q), q)
    keep = []
    for loss, q in sorted(coverage.items()):
        if not keep or keep[-1][1] > q[0]:
            keep.append([loss, *q])
    return {
        "moves": sum(q[3] for q in groups),
        "front": keep,
        "cheapest": min(groups, key=lambda a: (a[2], a[0], a[1])),
        "under41": min(
            (r for r in keep if r[0] <= 41), key=lambda q: q[1], default=None
        ),
    }


def details(G, A, sol, swap):
    """Recompute a one- or two-pivot plan, then restore every lost primary."""
    r = len(swap) // 2
    backup, drop = swap[:r], swap[r:]
    promoted = [429 + i for i in backup]
    ids = np.arange(435)
    Y = np.column_stack([A, np.zeros((429, 6), int)])
    if r:
        T = Matrix(G[np.ix_(backup, drop)])
        assert abs(T.det()) == 1
        B = np.array(T.inv().tolist(), dtype=int)
        Y -= (A[:, drop] @ B) @ G[backup]
        ids[drop + promoted] = ids[promoted + drop]
    H = G[:, ids]
    M = Matrix(H[:, 429:])
    assert abs(M.det()) == 1
    H = -np.array(M.inv().tolist(), dtype=int) @ H
    assert np.array_equal(H[:, 429:], -np.eye(6, dtype=int))
    Y = Y[:, ids]
    assert not np.any(Y[:, 429:])
    caps = sol[ids, 0]
    nominal = pv.service(H, caps)
    rules = sol[ids[:429], 1:] @ G[:, ids]
    providers = []
    for j in range(429):
        offers = np.flatnonzero(abs(H[:, j]) == 1)
        if offers.size:
            i = min(offers, key=lambda i: abs(H[i]).max())
            rules[j] = H[i] * H[i, j]
            providers.append([j, int(i)])
    assert np.all(np.diag(rules) == 1)
    assert np.array_equal(rules[:, :429], -rules[:, 429:] @ H[:, :429])
    assert np.array_equal(Y @ np.vstack((np.eye(429, dtype=int), G[:, :429]))[ids], A)
    assert nominal[1] == abs(rules).max() and nominal[0] == 429 - len(providers)
    peak = 0
    worst = None
    for j in range(429):
        m = int(abs(Y - Y[:, j, None] * rules[j]).max())
        if m > peak:
            peak, worst = m, j
    return {
        "swap": swap,
        "inverse": int(abs(Y).max()),
        "service": nominal,
        "full": peak,
        "example": int(ids[worst]),
        "suppliers": len({k for _, k in providers}),
    }
