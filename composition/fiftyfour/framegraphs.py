"""Reachability and projected supports at a fixed common intact basis."""

from collections import Counter
from itertools import product

import numpy as np

from ..fortyseven.common import get
from .ternary import binary, code, normal, representatives

LABELS = (2, 4, 10, 12, 14, 15)


def catalog(T):
    return [(np.array(A), np.array(B)) for A, B in T["bases"]]


def adjacency(good):
    index = {code(T): i for i, (T, U) in enumerate(good)}
    adj = [{} for _ in good]
    for k, (A, B) in enumerate(good):
        for i, j, z in product(range(3), range(3), (1, -1)):
            if i == j:
                continue
            U = A.copy()
            U[:, i] += z * U[:, j]
            v = index.get(code(normal(U)))
            if v is not None:
                adj[k][v] = (i, j, z)
    assert all(i in adj[v] for i, x in enumerate(adj) for v in x)
    return adj


def lengths(adj, I, roots):
    remain = set(I)
    depth = {}
    layer = list(roots)
    for k in layer:
        remain.remove(k)
        depth[k] = 0
    for k in layer:
        for j in adj[k]:
            if j in remain:
                remain.remove(j)
                layer.append(j)
                depth[j] = depth[k] + 1
    assert not remain
    return depth


def project(indices, J):
    return sum(1 << j for j in {indices[i] for i in J})


def options(X, Y, good):
    T, U = map(np.array, zip(*good, strict=True))
    entries = (X @ T, U @ Y, Y @ T, U @ X)
    exact, modular = [], []
    for A in entries:
        exact.append(set(map(int, np.flatnonzero(np.max(abs(A), axis=(1, 2)) <= 1))))
        modular.append(set(map(int, np.flatnonzero((A % 4 != 2).all(axis=(1, 2))))))
    # In columns 2,4,14 the stored basis is T. For 10,12,15 it is M=XT.
    for H in (exact, modular):
        H.extend([H[0] & H[1], set(range(len(good)))])
    return exact, modular


def run(times, inputs):
    T = get("ternary", inputs)
    good = catalog(T)
    adj = adjacency(good)
    ids = [tuple(k) for k in T["binary"]]
    e = ids.index((1, 2, 4))
    indices = [ids.index(binary(A)) for A, B in good]
    home = indices.index(e)
    diam = max(
        max(lengths(adj, range(len(good)), [i]).values()) for i in range(len(good))
    )
    tobase = max(lengths(adj, range(len(good)), [home]).values())
    frames = []
    cert = Counter()
    for X, Y in T["frames"]:
        X, Y = np.array(X), np.array(Y)
        exact, modular = options(X, Y, good)
        image = [indices, indices] + [[ids.index(binary(Y @ A)) for A, B in good]] * 2
        a, b = [
            [project(x, j) for x, j in zip(image, H[:4], strict=True)]
            for H in (exact, modular)
        ]
        assert all(m & n == m for m, n in zip(a, b))
        assert exact[4]
        sizes = []
        for H in exact:
            # One BFS certifies connectivity. Its eccentricity is also recorded.
            k = min(H)
            sizes.append([len(H), max(lengths(adj, H, [k]).values())])
        cert[tuple(map(tuple, sizes))] += 1
        frames.append(
            [int(max(abs(X).max(), abs(Y).max())), a, b, project(indices, exact[4])]
        )
    # For every binary intact basis test the graph with both mixed legs capped at two.
    large = []
    for A, B in representatives(good).values():
        X, Y = A.T, B.T
        I = [
            i
            for i, (P, Q) in enumerate(good)
            if max(abs(X @ P).max(), abs(Q @ Y).max()) <= 2
        ]
        assert project(indices, I) == (1 << len(ids)) - 1
        large.append([len(I), max(lengths(adj, I, [home]).values())])
    for i, j, *K in T["choices"]:
        # Check that every triple projection is covered, in both directions.
        y = {
            k
            for k, (x, z) in enumerate(T["frames"])
            if ids.index(binary(np.array(x).T)) == i and frames[k][3] >> j & 1
        }
        assert set(K) == y
    return {
        "frames": frames,
        "base": [len(good), sum(map(len, adj)) // 2, diam, tobase],
        "two": large,
        "profiles": [[list(map(list, k)), n] for k, n in sorted(cert.items())],
    }
