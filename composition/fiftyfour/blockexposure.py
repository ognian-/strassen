"""Common-first and interleaved peaks for the eight one-deletion orbits."""

from itertools import combinations, product

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._editframes import exact
from ._editlift import frame, full_frame
from ._paired import groups, height
from ._veronese import serialize
from .framegraphs import adjacency
from .ternary import binary, code, normal
from .twoheight import install, inverse3


def frames():
    rays = [
        x
        for x in product((0, -1, 1), repeat=3)
        if any(x) and next(i for i in x if i) > 0
    ]
    D = {}
    for cols in combinations(rays, 3):
        A = normal(np.array(cols).T)
        B = inverse3(A)
        if B is None:
            continue
        for C in (A, normal(B.T)):
            Y = inverse3(C)
            D[code(C)] = C, Y
    return [D[k] for k in sorted(D)]


def local(H):
    fixed = 1
    choices = []
    for I in groups(H).values():
        if len(I) == 1:
            fixed = max(fixed, height([H[I[0]]]))
            continue
        i, j = I
        u, v, w = H[i]
        t, x, y = H[j]
        assert np.array_equal(u, t)
        costs = [height([H[i], H[j]])]
        for e in (-1, 1):
            costs.extend(
                [
                    height([(t, v - e * x, w), (t, x, y + e * w)]),
                    height([(t, x - e * v, y), (t, v, w + e * y)]),
                ]
            )
        choices.append(costs)
    return fixed, choices


def parts(row, cap):
    # States 0,1,2,3,4 are the identity and four unit shears.
    # Either pair adding the same signed diagonal is adjacent.
    fixed, costs = row
    if fixed > cap:
        return []
    D = []
    for c in costs:
        valid = [j for j, t in enumerate(c) if t <= cap]
        if 0 in valid:
            D.append([frozenset(valid)])
        else:
            D.append(
                [
                    frozenset(L)
                    for L in ([t for t in valid if t <= 2], [t for t in valid if t > 2])
                    if L
                ]
            )
    return list(product(*D))


def dist(graph, root):
    todo = [root]
    D = {root: 0}
    for t in todo:
        for i in graph[t]:
            if i not in D:
                D[i] = D[t] + 1
                todo.append(i)
    return D


def calculate(levels, G, A, root, cap):
    common = {}
    C = {}
    dag = {}
    for i, r in enumerate(levels):
        C[i] = parts(r, cap)
        if C[i] and all(0 in t for t in C[i][0]):
            assert len(C[i]) == 1
            common[i] = []
    for i, P in C.items():
        for j, c in enumerate(P):
            dag[i, j] = [
                (n, k)
                for n in A[i]
                for k, d in enumerate(C[n])
                if all(x & y for x, y in zip(c, d, strict=True))
            ]
        if i in common:
            common[i] = [n for n in A[i] if n in common]
    assert all(v in dag[k] for v, r in dag.items() for k in r)
    dc = dist(common, root)
    da = dist(dag, (root, 0))

    def projections(vertices):
        out = set()
        for i, j in vertices:
            b = binary(G[i][0])
            Q = [{0 if t == 0 else 1 + (t - 1) % 2 for t in x} for x in C[i][j]]
            out.update((b, c) for c in product(*Q))
        return out

    u = projections([(i, 0) for i in dc])
    m = projections(da)
    w = projections(list(dag))
    assert u <= m <= w
    return {
        "cap": cap,
        "common": [len(common), len(dc), max(dc.values())],
        "all": [len(dag), len(da), max(da.values())],
        "ordered": 6 * len(u),
        "interleaved": 6 * len(m),
        "endpoints": 6 * len(w),
    }


def run(times, inputs):
    G = frames()
    A = adjacency(G)
    root = next(i for i, (X, Y) in enumerate(G) if np.array_equal(X, np.eye(3)))
    results = []
    for r, charges in zip(
        get("intact", inputs)["orbits"], get("twoheight", inputs), strict=True
    ):
        P = [tuple(map(np.array, s)) for s in r["products"]]
        a, X = full_frame(P)
        F, _ = frame(a, [0], X)
        assert np.array_equal(evaluation(F), exact(4, [0]))
        N = np.vstack([n.reshape(2, -1)[:, 1:] for s, n, w in F])
        assert all(
            any(np.array_equal(abs(t), e) for t in N) for e in np.eye(3, dtype=int)
        )
        levels = []
        for U, Y in G:
            H = install(F, U, Y)
            assert np.array_equal(evaluation(H), exact(4, [0]))
            levels.append(local(H))
        low, high = [calculate(levels, G, A, root, c) for c in (1, 2)]
        one = charges["one"] + charges["missed_one"]
        assert low["endpoints"] <= one and high["endpoints"] <= charges["two"]
        results.append(
            {
                "spare": r["spare"],
                "link": r["link"],
                "base": serialize(F),
                "one": low,
                "two": high,
                "target": [one, charges["two"]],
            }
        )
    return {"frames": len(G), "edges": sum(map(len, A)) // 2, "orbits": results}
