"""Reconstruct full grouped matrices and lift arbitrary bases after projection."""

from collections import Counter
from itertools import product

import numpy as np

from ..fiftythree._pairing import coefficients
from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._editframes import TRIPLES, exact, factors, flat, groupmat
from ._editlift import (
    dual_basis,
    frame,
    from_projection,
    full_frame,
    install,
    inverse,
    isolated,
    lift,
)
from ._paired import canonical, groups, height
from ._veronese import serialize
from .fourteen import commutant


def star(edits, masks, free=()):
    anchors = [TRIPLES[t] for t in edits]
    incoming = []
    outgoing = []
    for i, (t, b) in enumerate(zip(edits, masks, strict=True)):
        if b & 1:
            incoming.append((i, len(anchors)))
            anchors.append(TRIPLES[t ^ 1])
        if b & 2:
            outgoing.append((i, len(anchors)))
            anchors.append(TRIPLES[t ^ 2])
    anchors += list(free)
    K = np.zeros((2 * len(anchors), len(edits)), dtype=int)
    L = K.T.copy()
    own = [2 * i + 1 - t // 2 for i, t in enumerate(edits)]
    for i, z in enumerate(own):
        K[z, i] = 1
        L[i, 2 * i : 2 * i + 2] = 1
    for i, j in incoming:
        K[2 * j + 1 - edits[i] // 2, i] = 1
    for i, j in outgoing:
        L[i, 2 * j : 2 * j + 2] = 1
    X, _ = dual_basis(K, L, own)
    F, V = frame(tuple(anchors), edits, X % 2)
    O = install(F, V, len(edits))
    assert np.array_equal(evaluation(O), exact(len(X), edits))
    return O


def mix(F, edits, rng):
    G = [tuple(np.array(z % 2, dtype=int) for z in t) for t in F]
    m = len(G[0][1]) // 2
    for d in [
        *[np.flatnonzero(np.array(edits) == t) for t in range(4)],
        np.arange(len(edits), m),
    ]:
        if len(d) < 2:
            continue
        for _ in range(2 * len(d) + 1):
            i, j = rng.choice(d, 2, replace=False)
            for s, n, w in G:
                n.reshape(2, -1)[:, i] ^= n.reshape(2, -1)[:, j]
                w.reshape(2, -1)[:, j] ^= w.reshape(2, -1)[:, i]
    for g in groups(G).values():
        if len(g) < 2:
            continue
        for _ in range(2 * len(g) + 1):
            i, j = rng.choice(g, 2, replace=False)
            G[i][1][:] ^= G[j][1]
            G[j][2][:] ^= G[i][2]
    rng.shuffle(G)
    return G


def compare(P, H, edits):
    """Recover the omitted physical basis action from the two full groupings."""
    a, X = full_frame(P)
    b, Y = full_frame(H)
    assert a == b
    k = len(edits)
    T = X.copy()
    for s in set(a):
        ix = [i for i, v in enumerate(a) if v == s]
        R = [j for i in ix for j in (2 * i, 2 * i + 1)]
        M, N = [U[R, k:].reshape(len(ix), -1).T for U in (X, Y)]
        L = coefficients(M, N).T
        T[R, :] = np.kron(L, np.eye(2, dtype=int)) @ X[R, :] % 2
    B = inverse(T) @ Y % 2
    assert np.array_equal(B[k:], np.eye(len(X))[k:])
    assert not B[:k, k:].any()
    assert all(edits[i] == edits[j] for i, j in zip(*np.where(B[:k, :k]), strict=True))
    C = np.kron(np.eye(2, dtype=int), B.T)
    D = np.kron(np.eye(2, dtype=int), inverse(B).T)
    expect = {s: C @ Z @ D % 2 for s, Z in groupmat(P).items()}
    assert flat(expect) == flat(groupmat(H))
    return B[:k, :k]


def singleton(edits, t, rng):
    m = 2 * len(edits) + 1
    I = np.eye(2 * m, dtype=int)
    keep = [j for j in range(2 * m) if (j + 1) % m]
    F = [(s, b @ I[keep], w @ I[keep]) for s, b, w in canonical(edits)] if edits else []
    F.append((np.eye(4, dtype=int)[t], I[(t % 2 + 1) * m - 1], I[(t // 2 + 1) * m - 1]))
    # Only local changes and permutations. Keep the singleton block fixed.
    P = mix(F, edits + [4] * (m - len(edits)), rng)
    return height(isolated(P, edits, t))


def run(times, inputs):
    # Every physical basis up to intact permutations, full-label orbits
    # already counted independently.
    from .exposure import allframes

    rng = np.random.default_rng(55104)
    table = Counter()
    for r, P in allframes(get("intact", inputs)["orbits"]):
        H = groupmat(P, 1, True)
        U = from_projection(H, [0])
        assert flat(groupmat(U)) == flat(groupmat(P))
        table[height(lift(P, [0]))] += 1
    one = []
    for t, b in product(range(4), range(4)):
        F = star([t], [b])
        P = mix(F, [t], rng)
        H = groupmat(P, 1, True)
        assert commutant(factors(H), "binary")[1] == commutant(P, "binary")[1] == 1
        U = from_projection(H, [t])
        assert flat(groupmat(U)) == flat(groupmat(P))
        one.append([t, b, height(F), height(lift(P, [t]))])
    larger = []
    for d, b, q in [
        ([], [], [9, 6, 9, 14]),
        ([0, 0], [1, 2], []),
        ([0, 0], [0, 3], []),
        ([1, 1, 2], [3, 3, 2], [13]),
        ([3, 2, 1, 0], [3, 3, 3, 3], []),
        ([0, 3, 1, 2, 1, 2, 0, 3], [1, 2, 2, 1, 3, 0, 1, 2], [7, 6, 9]),
    ]:
        G = star(d, b, q)
        rows = []
        for _ in range(8):
            P = mix(G, d, rng)
            H = groupmat(P, len(d), True)
            Q = from_projection(H, d)
            U = compare(P, Q, d)
            V = lift(P, d)
            rows.append(
                [
                    height(Q),
                    height(V),
                    int(np.count_nonzero(U ^ np.eye(len(d), dtype=int))),
                ]
            )
        e = {
            "edits": d,
            "links": b,
            "free": q,
            "terms": len(G),
            "base_height": height(G),
            "samples": rows,
        }
        if d == [0, 0]:
            e["base"] = serialize(G)
            e["commutant"] = commutant(
                [tuple(np.asarray(v % 2, dtype=int) for v in x) for x in G], "binary"
            )[1]
        larger.append(e)
    saved = Counter()
    for k in range(4):
        for d in product(range(4), repeat=k):
            for t in range(4):
                saved[singleton(list(d), t, rng)] += 1
    return {
        "direct_lift_224": sorted(table.items()),
        "stars": one,
        "larger": larger,
        "singleton": sorted(saved.items()),
    }
