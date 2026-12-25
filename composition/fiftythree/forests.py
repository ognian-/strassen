"""Exact response and memory tables over every unshared reassociation."""

import json
from itertools import combinations
from math import prod
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fortysix.compiler import graph
from ._forests import OPEN, axes, distances, feed, index, number, synthesize, unrank
from ._ties import first_difference
from .radii import frontier


def decode(raw):
    *lines, payload = raw.split(b"\n", 48)
    log = [list(map(int, q.split())) for q in lines]
    N = prod(map(len, axes()))
    V = np.frombuffer(payload, dtype=np.uint32, count=N)
    cost = np.frombuffer(payload, dtype=np.uint8, offset=4 * N).reshape(N, 50)
    key = np.flatnonzero(V)
    assert log[-1][1] == len(key) and np.all(cost[key, 21] == 17)
    assert not np.any(cost[V == 0])
    assert np.array_equal(cost[key, :19].min(1), V[key] >> 24)
    return log, key, cost


def cherry(t):
    return len(t) == 2 and (t == ((37,), (41,)) or any(cherry(r) for r in t))


def stats(x):
    return [
        [int(h), int(n)] for h, n in zip(*np.unique(x, return_counts=True), strict=True)
    ]


def mask(q):
    return q.astype(np.uint32) @ (np.uint32(1) << np.arange(19, dtype=np.uint32))


def members(m):
    return [g for j, g in enumerate(OPEN) if m >> j & 1]


def classes(t):
    out = []
    for j in range(5):
        labels = {}
        for i, v in enumerate(np.moveaxis(t, j, 0)):
            labels.setdefault(v.tobytes(), []).append(i)
        out.append(list(labels.values()))
    return out


def describe(K, X, C):
    Z = []
    for m, n in stats(X):
        S = X == m
        Z.append([members(m), n, int(K[S][0]), int(C[S].min()), int(C[S].max())])
    return Z


def observation(K, U, T):
    C = U[:, :19].min(1)
    regret = np.where(U[:, :19] == 255, 255, U[:, :19] - C[:, None])
    opt = mask(regret == 0)
    viable = mask(regret < 255)
    sign = np.array(list(map(cherry, axes()[0])))
    assert int(sign.sum()) == 15
    bit = sign[K // prod(T[1:])]
    assert np.array_equal(bit, (viable & 1) != 0)
    for pair, test in [((19, 39), True), ((24, 39), False)]:
        choice = np.where(bit, *map(OPEN.index, pair))
        assert np.all(regret[np.arange(len(K)), choice] < 255)
        if not test:
            assert regret[np.arange(len(K)), choice].max() == 17
    # Conditional on all other tree coordinates, give one incompatible
    # pair per missing input. The first conflicts even at feasibility.
    pairs = []
    for j in range(5):
        h = 255 if j == 0 else 17
        A = np.full(prod(T), (1 << 19) - 1, dtype=np.uint32)
        A[K] = mask(regret < h)
        L = np.moveaxis(A.reshape(T), j, -1)
        obstructions = np.where(np.bitwise_and.reduce(L, axis=-1) == 0)
        fixed = tuple(int(x[0]) for x in obstructions)
        u, v = next(
            (x, y)
            for x, y in combinations(range(T[j]), 2)
            if not L[fixed][x] & L[fixed][y]
        )
        rows = []
        for i in [u, v]:
            k = number((*fixed[:j], i, *fixed[j:]))
            a = np.searchsorted(K, k)
            assert K[a] == k
            rows.append([k, unrank(k), U[a, :19].tolist(), members(int(A[k]))])
        pairs.append([j, h, len(obstructions[0]), rows])
    pair = pairs[0][-1]
    G = [graph(synthesize(q[1])) for q in pair]
    delta = first_difference(G, 6)
    assert delta[0] == [1, 19, 177, 218] and delta[1] == (24, 31, 37, 41)
    menus = []
    for d, eps in ((2, 6), (3, 0)):
        X = np.unique(mask(regret <= eps)).tolist()
        M = [
            list(h)
            for h in combinations(OPEN, d)
            if all(any(a >> OPEN.index(i) & 1 for i in h) for a in X)
        ]
        assert M
        menus.append([d, eps, M])
    Z, index = np.unique(mask(regret < 6), return_index=True)
    pack = next(
        H
        for H in combinations(zip(Z.tolist(), index.tolist(), strict=True), 3)
        if all(not x[0] & y[0] for x, y in combinations(H, 2))
    )
    witnesses = [[int(K[i]), members(S), U[i, :19].tolist()] for S, i in pack]
    slices = []
    for x in [viable > 0, viable, opt, C]:
        Y = np.zeros(prod(T), dtype=x.dtype)
        Y[K] = x
        slices.append(classes(Y.reshape(T)))
    assert slices[0] == slices[1]
    return {
        "possible": describe(K, viable, C),
        "optimal": describe(K, opt, C),
        "pairs": pairs,
        "compare": delta,
        "menus": menus,
        "pack": witnesses,
        "families": slices,
        "yes": np.flatnonzero(sign).tolist(),
    }


def radii(T, K, U, checks):
    X = np.zeros(T, dtype=np.uint8)
    for j, A in enumerate(distances()):
        pattern = [1] * 5
        pattern[j] = -1
        X += np.array(list(map(len, A)), np.uint8).reshape(pattern)
    dist = X.ravel()[K]
    V = U[:, [19, 20, 42, 43]]
    C = U[:, :19].min(axis=1)
    raised = U[:, 22:42]
    assert np.all(raised[:, -1] == C)
    exact = {}
    for h in checks:
        i = h["index"]
        k = np.searchsorted(K, i)
        assert K[k] == i and dist[k] == len(h["edits"])
        rows = []
        for q, n, _, a, *_ in h["cases"]:
            assert a == q and n > 0
            rows.append(tuple(q))
        assert V[k].tolist() == list(map(min, zip(*rows, strict=True)))
        exact[i] = rows
    ledger = []
    for d in range(int(X.max()) + 1):
        I = dist <= d
        H = np.flatnonzero(I)
        lower = V[I]
        true = {i: u for i, u in exact.items() if X.ravel()[i] <= d}
        P = frontier({q for R in true.values() for q in R})
        covered = np.any(np.all(np.array(P)[:, None, :] <= lower, axis=2), axis=0)
        misses = K[H[~covered]].tolist()
        # A menu of known physical plans must dominate all *independent*
        # floors or solve the full four-way problem on each exception.
        assert all(i in true for i in misses)
        c = int(C[I].min())
        min_rise = int(next(j + 1 for j, t in enumerate(raised[I].min(0)) if t == c))
        assert c == min(a + b for a, b, _, _ in P)
        assert min_rise == min(r + s for a, b, r, s in P if a + b == c)
        ledger.append(
            [
                d,
                int((X <= d).sum()),
                len(H),
                c,
                int((C[I] == c).sum()),
                min_rise,
                misses,
                P,
            ]
        )
    return {
        "tables": ledger,
        "distances": stats(X),
        "viable": stats(dist),
        "optimal": stats(dist[C == C.min()]),
        "axes": [stats(list(map(len, R))) for R in distances()],
    }


def analyze(raw, inputs):
    log, K, B = decode(raw)
    read = lambda name: json.loads((inputs / (name + ".json")).read_text())
    ids = read("focus")["ids"]
    for i, r in zip(ids, read("smooth")["rows"], strict=True):
        assert (r[4] == 999) == (not B[i, 21])
        if r[5]:
            assert int(B[i, :19].min()) == r[4]
            assert (
                sum(1 << (g - 19) for j, g in enumerate(OPEN) if B[i, j] < 255) == r[5]
            )
    U = B[K]
    T = tuple(map(len, axes()))
    return {
        "axes": T,
        "index": index(K, U[:, :19]),
        "checks": [len(ids), len(set(ids))],
        "layers": log,
        "visits": [sum(x[j] for x in log) for j in (1, 2)],
        "radius": radii(T, K, U, read("radii")),
        "observer": observation(K, U, T),
        "starts": stats(U[:, 42] * 16 + U[:, 43]),
        "floors": [stats(U[:, j]) for j in (19, 20, 21, 34, 35, 42, 43)],
        "delta": stats(U[:, :19].min(1) - U[:, 19] - U[:, 20]),
    }


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = Path(d) / "forest"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("forest.cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output([str(exe)], input=feed().encode())
    return analyze(result, inputs)
