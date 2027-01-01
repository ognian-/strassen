"""Symmetric incidence in the 78-point germ."""

from random import Random

import numpy as np

from ..sixtyfour.motion import D, E, P, contacts, evals, inverse, jet, periods, pivots
from ._write import emit

ROOT = 64
DEPENDENT = [17, 18, 23, 24, 1, 6, 28, 31, 16, 19, 27, 32, 8, 13, 22, 25, 33, 38, 3, 4]


def setup():
    z = contacts()
    J = evals(z)
    assert pow(ROOT, 6, P) == D[1][2]
    h = np.array([pow(ROOT, k, P) for i, j, k in E])
    plus = (J[:, :28] + J[:, 28:] * h) % P
    minus = (J[:, :28] - J[:, 28:] * h) % P

    def mate(row):
        x, y, v, w = map(int, row)
        return [v, ROOT * w % P, x, pow(ROOT, -1, P) * y % P]

    keys = {tuple(row): j for j, row in enumerate(z)}
    perm = [keys[tuple(mate(t))] for t in z]
    assert all(perm[j] == i for i, j in enumerate(perm))
    return z, J, h, plus, minus, perm


def select(k, seed, root):
    z, J, h, plus, minus, perm = setup()
    rng = Random(seed)
    nodes = rng.sample([i for i, j in enumerate(perm) if i < j], k // 2) + [root]
    if seed < 0:
        nodes = DEPENDENT + ([2, 9] if k == 45 else []) + [root]
    assert perm[root] == root
    labels = sorted(set(nodes + [perm[i] for i in nodes]))
    assert len(labels) == k
    return z, J, h, plus, minus, perm, nodes, labels, rng


def trial(k, seed, root=7, order=21, paired=True):
    z, J, h, plus, _minus, _perm, nodes, labels, rng = select(k, seed, root)
    if not paired:
        nodes, plus = labels, J
    cols = list(pivots(plus[nodes]))
    if len(cols) < len(nodes):
        return None
    cols2 = list(pivots(J[labels]))
    c = np.zeros((order + 1, 56), int)
    for i in range(3):
        c[0, E.index(tuple(6 * int(i == b) for b in range(3)))] = 1
    free = sorted(set(range(plus.shape[1])) - set(cols))
    c[1, free] = [rng.randrange(P) for _ in free]
    c[0, 28:] = c[0, :28] * h % P
    if paired:
        c[1, 28:] = c[1, :28] * h % P
    w = np.zeros((len(c), len(nodes), 4), int)
    w[0] = z[nodes]

    def unit(t):
        t[1] = 1
        e = jet(w[:2], c[:2])[1]
        t[1] = 0
        return e

    c1 = c[1].copy()
    c[1] = 0
    A = np.stack([unit(w[:, :, i]) for i in range(4)], axis=2)
    B = (
        np.stack(
            [
                unit(c[:, i]) + (h[i] * unit(c[:, 28 + i]) if paired else 0)
                for i in cols
            ],
            axis=2,
        )
        % P
    )
    assert np.array_equal((B[:, 0] + B[:, 1] - 6 * B[:, 4]) % P, plus[nodes][:, cols])
    c[1] = c1
    U = inverse(plus[nodes][:, cols])
    V = np.stack([inverse(m[:4]) for m in A])
    for i in range(1, len(c)):
        err = jet(w[: i + 1], c[: i + 1])[-1]
        t = -U @ (err[:, 0] + err[:, 1] - 6 * err[:, 4]) % P
        c[i, cols] = t
        if paired:
            c[i, 28:] = c[i, :28] * h % P
        w[i] = (-V @ (err[:, :4] + B[:, :4] @ t)[:, :, None])[:, :, 0] % P
    assert not jet(w, c).any()
    fail = np.flatnonzero(J @ c[1] % P == 0).tolist()
    if order == 1:
        return len(cols2), len(cols), fail, labels
    a, b = [periods(v, d) for v, d in zip(np.hsplit(c, 2), D, strict=True)]
    H = np.array(
        [
            pow(ROOT, r, P)
            for l in (0, 6, 12)
            for j in range(5)
            for r in range(5)
            for i in range(5)
            if i + j + r == l
        ]
    )
    if paired:
        assert np.array_equal(a * H % P, b)

    def inv(t):
        return (
            int(t[21] @ inverse(t[:21])[:, -1])
            - int(t[3, -1]) * pow(int(t[2, -1]), -1, P)
        ) % P

    ind = list(pivots(a.T))
    return {
        "seed": seed,
        "nodes": nodes,
        "labels": labels,
        "unsmoothed": fail,
        "rank_lower": len(cols2),
        "sym": len(cols),
        "tangent": c[1].tolist(),
        "span": ind,
        "value": [inv(a), inv(b)] if len(ind) == 21 and a[2, -1] else None,
    }


def weighted():
    from collections import Counter

    z, j, *_ = setup()
    xy = (
        np.einsum(
            "ni,nj->nij",
            np.c_[np.ones(78, int), z[:, :2]],
            np.c_[np.ones(78, int), z[:, 2:]],
        ).reshape(78, 9)
        % P
    )
    T = (xy[:, :, None] * j[:, None, :] % P).reshape(78, -1)
    p = list(pivots(T))
    r = list(pivots(T[:, p].T))
    s = sorted(set(range(78)) - set(r))
    R = T[s][:, p] @ inverse(T[r][:, p]) % P
    N = np.zeros((78, len(s)), int)
    N[r] = -R.T % P
    N[s] = np.eye(len(s), dtype=int)
    assert not (N.T @ T % P).any() and len(s) == 2

    def proj(x):
        i = next(i for i in x if i)
        return tuple(int(k) for k in x * pow(int(i), -1, P) % P)

    counts = Counter(proj(x) for x in N)
    return {
        "rank": len(p),
        "left": N.tolist(),
        "directions": [[*a, v] for a, v in sorted(counts.items())],
        "minimum": 78 - max(counts.values()),
    }


def cyclotomic():
    from math import prod

    z = setup()[0][DEPENDENT]
    b = int(z[0, 1])

    def roots(p):
        return [i for i in range(1, p) if pow(i, 12, p) == p - 1 and pow(i, 8, p) != 1]

    ex = {pow(roots(P)[0], i, P): i for i in range(24)}

    def exp(x, y):
        return [(ex[x] * i + ex[y * pow(b, -1, P) % P] * j) % 24 for _, i, j in E]

    lhs, rhs = (
        np.array([exp(int(u), int(v) * q % P) for u, v in z[:, a : a + 2]])
        for a, q in ((0, 1), (2, ROOT))
    )

    def rank(m, p):
        m = m.copy() % p
        r = 0
        for c in m.T:
            t = np.flatnonzero(c[r:])
            if not len(t):
                continue
            k = r + t[0]
            m[[r, k]] = m[[k, r]]
            m[r] = m[r] * pow(int(c[r]), -1, p) % p
            m[r + 1 :] = (m[r + 1 :] - c[r + 1 :, None] * m[r]) % p
            r += 1
        return r

    primes = [97, 193, 241, 313, 337, 409, 433, 457, 577]
    assert prod(primes) > 80**10
    ranks = []
    for p in primes:
        assert all(p % d for d in range(2, int(p**0.5) + 1))
        row = []
        for i in roots(p):
            x = np.array([pow(i, e, p) for e in range(24)])
            row.append(rank(x[lhs] - x[rhs], p))
        assert len(row) == 8 and max(row) <= 19
        ranks.append(row)
    return {"primes": primes, "ranks": ranks, "b": b}


def run():
    data = [trial(n, 0) for n in (41, 45)]
    assert all(t["labels"] == t["unsmoothed"] and len(t["span"]) == 21 for t in data)
    dep = []
    for n in 41, 45:
        r, s, f, l = trial(n, -1, order=1)
        dep.append({"rank": r, "sym": s, "labels": l, "extra": sorted(set(f) - set(l))})
        assert r == n - 1
    return {
        "regular": data,
        "broken": trial(41, 0, paired=False),
        "dependent": dep,
        "weighted": weighted(),
        "certificate": cyclotomic(),
    }


if __name__ == "__main__":
    emit(run)
