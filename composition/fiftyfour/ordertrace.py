"""Physical unit moves inside the complete height-one component for two 14s."""

from collections import Counter
from itertools import product

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._editframes import exact
from ._paired import groups, height
from ._veronese import serialize
from .orderpeak import moves, whole
from .ternary import binary, code
from .twoheight import install, inverse3


def indices(raw):
    a = sorted({x for x, c in raw})
    b = sorted({t for x, c in raw for l in c for t in l})
    U = {x: i for i, x in enumerate(a)}
    V = {x: i for i, x in enumerate(b)}
    out = []
    for x, c in raw:
        out.extend((U[x], *v) for v in product(*(sorted(V[j] for j in q) for q in c)))
    v = (
        U[code(np.eye(3, dtype=int))],
        *(V[code(np.eye(2, dtype=int))] for _ in raw[0][1]),
    )
    h = out.index(v)
    out[0], out[h] = out[h], out[0]
    return a, b, out


def graphs(X, T, states):
    def edges(M, n):
        U = {v: i for i, v in enumerate(M)}
        return [
            sorted({U[t] for op, t in moves(np.array(r).reshape(n, n)) if t in U})
            for r in M
        ]

    x, y = edges(X, 3), edges(T, 2)
    I = {s: i for i, s in enumerate(states)}
    assert len(I) == len(states)
    A = []
    B = []
    for s in states:
        A.append([I[t] for j in x[s[0]] if (t := (j, *s[1:])) in I])
        J = []
        for k, r in enumerate(s[1:], 1):
            for j in y[r]:
                t = (*s[:k], j, *s[k + 1 :])
                if t in I:
                    J.append(I[t])
        B.append(J)
    for G in [A, B]:
        assert all(i in G[j] for i, r in enumerate(G) for j in r)
    return A, B


def reach(G, starts):
    seen = set(starts)
    L = sorted(seen)
    for i in L:
        for j in G[i]:
            if j not in seen:
                seen.add(j)
                L.append(j)
    return seen


def search(A, B, allowed=None):
    todo = [0]
    paths = {0: (0, None)}
    for i in todo:
        for j in (*A[i], *B[i]):
            if j not in paths and (allowed is None or j in allowed):
                paths[j] = paths[i][0] + 1, i
                todo.append(j)
    return paths


def trace(P, X, T, states, paths, i):
    ix = []
    while i is not None:
        ix.append(i)
        i = paths[i][1]
    out = []
    previous = None
    for v in reversed(ix):
        s = states[v]
        labels = [a for a, r in groups(P).items() if len(r) == 2]
        frames = [X[s[0]], *(T[j] for j in s[1:])]
        step = None
        if previous is not None:
            [(j, f, g)] = [
                (j, f, g)
                for j, (f, g) in enumerate(zip(previous, frames, strict=True))
                if f != g
            ]
            n = 3 if not j else 2
            act = next(op for op, t in moves(np.array(f).reshape(n, n)) if t == g)
            step = ["intact" if not j else labels[j - 1], *act]
        previous = frames
        H = np.array(frames[0]).reshape(3, 3)
        F = install(P, H, inverse3(H))
        for t, z in zip(labels, frames[1:], strict=True):
            i, j = groups(F)[t]
            a, b, w = F[i]
            _, c, y = F[j]
            U = np.array(z).reshape(2, 2)
            h, k, l, m = z
            W = np.column_stack([w, y]) @ U
            N = np.column_stack([b, c]) @ np.array([[m, -l], [-k, h]]) * (h * m - k * l)
            F[i] = a, N[:, 0], W[:, 0]
            F[j] = a, N[:, 1], W[:, 1]
        assert height(F) == 1 and np.array_equal(evaluation(F), exact(4, [0]))
        out.append({"move": step, "bases": frames})
    return {"steps": out, "products": serialize(F)}


def run(times, inputs):
    result = get("orderpeak", inputs)
    r = get("blockexposure", inputs)["orbits"][-1]
    P = [tuple(map(np.array, s)) for s in r["base"]]
    X, T, states = indices(whole(P, expanded=True))
    assert len(states) == result["vertices"]
    A, B = graphs(X, T, states)
    paths = search(A, B)
    assert len(paths) == len(states)
    xb = [binary(np.array(t).reshape(3, 3)) for t in X]
    tb = [binary(np.array(t).reshape(2, 2)) for t in T]
    ids = [(xb[s[0]], *(tb[i] for i in s[1:])) for s in states]

    def names(L):
        return {ids[j] for j in L}

    allnames = names(paths)
    assert 6 * len(allnames) == result["free"]
    shortest = {}
    for i, (d, p) in paths.items():
        shortest.setdefault(ids[i], i)
    length = Counter(paths[i][0] for i in shortest.values())
    sums = []
    best_stages = {k: None for k in allnames}
    for G, H in ((A, B), (B, A)):
        q = {0}
        z = []
        for j in range(1, len(states) + 1):
            old = q
            q = reach(G if j % 2 else H, q)
            M = names(q)
            z.append(6 * len(M))
            for k in M:
                if best_stages[k] is None or best_stages[k] > j:
                    best_stages[k] = j
            if len(M) == len(allnames) and j >= 2:
                break
            if j >= 2 and q == old:
                break
        sums.append(z)
    assert sums[0][1] == result["ordered"]
    bound = {}
    xx = [
        max(abs(np.array(z)).max(), abs(inverse3(np.array(z).reshape(3, 3))).max())
        for z in X
    ]
    tt = [max(map(abs, t)) for t in T]
    for cap in (1, 2, 3):
        q = {
            i
            for i, s in enumerate(states)
            if xx[s[0]] <= cap and max(tt[t] for t in s[1:]) <= cap
        }
        bound[cap] = [len(q), 6 * len(names(q)), 6 * len(names(search(A, B, q)))]
    d = max(best_stages.values())
    key = max(
        (k for k in allnames if best_stages[k] == d),
        key=lambda k: (paths[shortest[k]][0], k),
    )
    return {
        "states": len(states),
        "edges": [sum(map(len, G)) // 2 for G in (A, B)],
        "depth": [[i, 6 * k] for i, k in sorted(length.items())],
        "common_first": sums[0],
        "local_first": sums[1],
        "fewest_phases": [
            [i, 6 * k] for i, k in sorted(Counter(best_stages.values()).items())
        ],
        "basis_caps": [[i, *v] for i, v in bound.items()],
        "example": {
            "min_phases": d,
            "length": paths[shortest[key]][0],
            "binary": key,
            **trace(P, X, T, states, paths, shortest[key]),
        },
    }
