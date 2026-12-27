"""Three canonical pairs. Compression tests, equal-label frames and write prices."""

from itertools import combinations, permutations, product
from time import perf_counter

import numpy as np
from sympy import Matrix, diag, eye, kronecker_product, zeros
from sympy import Rational as Q

from ..fiftyfour._veronese import AXES, J, build, index, sections
from ..fiftyfour._writecost import bases, junction


def frames(links, x=(1, 2, 3)):
    y = tuple(6 / Q(w) for w in x[-1:] + x[:-1])
    alpha = [Q(v, u) for u, v in zip(x, y)]
    R = [diag(1, a) for a in alpha]
    A = eye(3)
    C = eye(3)
    for i, j in links:
        A[j, i] = 1 + (i == 2)
        C[i, j] = -A[j, i] * (y[j] - alpha[j] * x[i]) / (y[j] - alpha[i] * x[i])
    U = {(0, 1): eye(3), (1, 0): eye(3)} | {(u, 1): A[:, j] for j, u in enumerate(x)}
    V = {(-1, 0): eye(3), (0, 1): eye(3)} | {(-1, v): C[:, j] for j, v in enumerate(y)}
    return R, U, V


def gen(R, A, C):
    L, B = sections(R, A, C)
    assert L.det() and sum(B.values()) == 18
    G = L.inv()
    for (x, y), size in B.items():
        S = G.extract(index(C, 3, y), index(A, 3, x))
        assert S.rank() == size
        if not size:
            continue
        U = Matrix.vstack(*[(J * Matrix(y)).T * R[j] for j in range(3)])
        W = Matrix.vstack(*[(U[j, :].T * C[y][j, :]) for j in range(3)])
        N = Matrix.vstack(*[(J * Matrix(x)) * A[x][j, :] for j in range(3)])
        H = kronecker_product(eye(2), W) * S * kronecker_product(eye(2), N).T
        yield tuple(Matrix(x) * Matrix(y).T), H
    for i, r in enumerate(R):
        w = eye(6)[2 * i : 2 * i + 2, :]
        n = r.inv().T * w
        yield tuple(r.T), w.reshape(12, 1) * n.reshape(1, 12)


def addresses(I):
    return [k + 2 * i for k in (0, 1, 6, 7) for i in I]


def verify(groups):
    # Check all four short slices including absent cells at each long address.
    for a, b in product(range(2), repeat=2):
        value = sum((s[2 * a + b] * G for s, G in groups), zeros(12))
        target = zeros(12)
        target[6 * a : 6 * a + 6, 6 * b : 6 * b + 6] = eye(6)
        assert value == target


def crossed(s, H):
    # Rank-preserving crossed identity on the rank-one short terms.
    return Matrix(
        24,
        24,
        lambda r, c: s[2 * (c // 12) + (r // 6) % 2] * H[6 * (r // 12) + r % 6, c % 12],
    )


def rational(links):
    R, A, C = frames(links)
    groups = list(gen(R, A, C))
    verify(groups)
    W = []
    for s, G in groups:
        L, B = G.rank_decomposition()
        W.extend((s, list(L[:, j]), list(B[j, :])) for j in range(L.cols))
    assert len(W) == 21
    graph = [
        [
            sum(
                G.extract(addresses([i]), addresses([j])).rank() for s, G in groups[:-3]
            )
            for j in range(3)
        ]
        for i in range(3)
    ]
    invariant = []
    ranks = []
    crossed_blocks = [crossed(s, G) for s, G in groups]
    assert sum(crossed_blocks, zeros(24)) == eye(24)
    for size in (1, 2, 3):
        for I in combinations(range(3), size):
            if all(graph[i][j] == 0 for i in range(3) if i not in I for j in I):
                invariant.append(I)
            subset = addresses(I)
            active = subset + [j + 12 for j in subset]
            count = sum(G.extract(subset, subset).rank() for s, G in groups)
            raw = sum(
                any(w[j] for j in subset) and any(n[j] for j in subset) for s, w, n in W
            )
            projectors = [P.extract(active, active) for P in crossed_blocks]
            obstruction = next(
                (
                    [i, j]
                    for i, P in enumerate(projectors)
                    for j, B in enumerate(projectors)
                    if P * B != (P if i == j else zeros(len(active)))
                ),
                None,
            )
            assert (count == 7 * size) == (obstruction is None)
            ranks.append([I, raw, count, obstruction])
    return {
        "links": links,
        "graph": graph,
        "invariant": invariant,
        "compressions": ranks,
        "terms": [[list(map(str, f)) for f in t] for t in W],
    }


def matrices():
    U = Matrix([[1, 0, 1], [0, 1, 1]])
    for p in permutations(range(3)):
        a = U[:, p[0]]
        b = U[:, p[1]]
        if sum(abs(v) for v in a + b) > 2:
            b = -b
        M = Matrix.hstack(a, b)
        yield M * (-J)


def normalized(l):
    R = [list(matrices())[j] for j in l]
    D = {x: eye(3) for x in AXES[:3]}
    P, *_ = build(R, D, D)
    assert max(abs(u) for term in P for f in term for u in f) == 1
    groups = {}
    for s, n, w in P:
        a = tuple(s)
        groups.setdefault(a, []).append((w, n))
    return {
        a: (
            np.array([w for w, n in B]).reshape(len(B), 2, -1) % 2,
            np.array([n for w, n in B]).reshape(len(B), 2, -1) % 2,
        )
        for a, B in groups.items()
    }


def panels(label):
    for W, N in normalized(label).values():
        _words, X, Y = bases(len(W))
        U, V = (
            (X.transpose(0, 2, 1) @ W.reshape(len(W), -1) % 2).reshape(
                len(X), len(W), 2, 6
            ),
            (Y @ N.reshape(len(W), -1) % 2).reshape(len(Y), len(W), 2, 6),
        )
        assert np.array_equal(U[0], W)
        yield U, V


def dist(W, N, weak=False):
    if W.shape[1] == 1:
        return np.array([0])
    moves, adj = junction(W.shape[1])

    def cost(S):
        if weak:
            return (S.sum(3) > 0).sum(2)
        return S.sum((2, 3))

    w, n = cost(W), cost(N)
    d = np.array([0] + [1000] * (len(W) - 1))
    b = np.array([w[:, j] + n[:, i] for i, j in moves]).T
    while True:
        z = np.minimum(d, (b + d[adj]).min(1))
        if np.array_equal(z, d):
            return z
        d = z


def common(W, N, i, j):
    u, v = W.copy(), N.copy()
    c = u[:, :, :, j].sum((1, 2)) + v[:, :, :, i].sum((1, 2))
    u[:, :, :, i] ^= u[:, :, :, j]
    v[:, :, :, j] ^= v[:, :, :, i]
    return c, u, v


def key(M):
    return tuple(sorted(sum((x & 1) << j for j, x in enumerate(y)) for y in M.T))


def paths(W, N):
    D, _, _ = bases(W.shape[1])
    costs = dict(zip(D, dist(W, N)))
    records = {}
    todo = [(np.eye(W.shape[1], dtype=int), np.eye(W.shape[1], dtype=int), [])]
    w = W[0].sum((1, 2))
    n = N[0].sum((1, 2))
    while todo:
        P, Q, t = todo.pop()
        s = key(P)
        if s in records:
            continue
        records[s] = t
        for i, j, z in product(range(W.shape[1]), range(W.shape[1]), (1, -1)):
            if i == j:
                continue
            A, B = P.copy(), Q.copy()
            A[:, i] += z * A[:, j]
            B[j] -= z * B[i]
            if np.abs(A).max() > 1 or np.abs(B).max() > 1:
                continue
            a = key(A)
            if a in records:
                continue
            c = w @ np.abs(P[:, j]) + n @ np.abs(Q[i])
            if costs[a] == costs[s] + c:
                todo.append((A, B, t + [(i, j, z)]))
    assert len(costs) == len(records)
    return records


def evalwrite(label):
    G = list(panels(label))
    budget = [dist(*s) for s in G]
    weak = [dist(*s, True) for s in G]
    D = []
    for i, j in permutations(range(6), 2):
        costs, Q, V = zip(*(common(w, n, i, j) for w, n in G))
        val = [dist(w, n) for w, n in zip(Q, V)]
        score = sum(max(d - f - c) for d, f, c in zip(budget, val, costs))
        save = sum(max(d - f - c) for d, f, c in zip(budget, weak, costs))
        floor = np.zeros((6, 6), dtype=int)
        for w, n in zip(Q, V):
            floor += (w.sum((1, 2))[:, None, :] + n.sum((1, 2))[:, :, None]).min(0)
        extra = min(floor[x, y] for x, y in permutations(range(6), 2))
        D.append([score, save, save - extra, i, j])

    assert max(a[0] for a in D) < 0 and max(a[2] for a in D) < 0
    routes = []
    hist = {0: 1}
    for (w, n), prices in zip(G, budget):
        p = paths(w, n)
        B = bases(w.shape[1])[0]
        routes.append(p[B[int(prices.argmax())]])
        counts = {}
        for k, v in hist.items():
            for c in prices:
                counts[int(k + c)] = counts.get(int(k + c), 0) + v
        hist = counts
    return {
        "labels": label,
        "lists": sum(hist.values()),
        "prices": sorted(hist.items()),
        "maxima": list(map(int, np.max(D, axis=0)[:3])),
        "farthest": routes,
    }


def run(times, inputs):
    t = perf_counter()
    links = [[], [(0, 1)], [(0, 1), (0, 2)], [(0, 1), (1, 2)], [(0, 1), (1, 2), (2, 0)]]
    exact = [rational(e) for e in links]
    times["rational"] = perf_counter() - t
    trials = [evalwrite(h) for h in combinations(range(6), 3)]
    return {"frames": exact, "writes": trials}
