"""Independent exact lifting of the signed label distance to every graph prefix."""

from collections import Counter
from itertools import pairwise

from ..fortyfive.exchange import e
from ..fortyseven.common import get
from .cores import native
from .silence import SIG, atlas


def records(graphs):
    A = atlas()[0]
    yield str(len(A))
    for delta, i, a, b in A:
        yield f"{delta} {a} {b}"
    yield str(len(graphs))
    for case, _, _ in graphs:
        g = e.graph(tuple(case))
        adj = [[] for _ in range(429)]
        for a, b, w in e.edges(tuple(case)):
            adj[a].append(b)
            assert w[1] == 1
        yield f"{g['root']} {case[3]}"
        for i, E in enumerate(adj):
            assert E == sorted(E) and len(E) == 6
            yield " ".join(f"{j} {SIG.index(g['labels'][i, j][case[2]])}" for j in E)


def witness(k, n, u, case, g):
    if k < 0:
        return None
    h = [next(u) for _ in range(n + 1)]
    label, c = next(u) + 1, next(u)
    assert h[0] == h[-1] == g["root"] and g["root"] not in h[1:7]
    if k & 1:
        assert case[-1] in h
    if k & 2:
        assert h[0] not in h[1:-1]
    if k & 4:
        assert all(h[i - 1] != h[i + 1] for i in range(1, n))
    word = tuple(g["labels"][a, b][case[2]] for a, b in pairwise(h))
    V = e.old.reading("late1", word)
    assert V[label] != V[9 + label] and sum(V[9:]) - sum(V[:9]) == c >= 1
    return [h, label, c]


def run(times, inputs):
    S = get("silence", inputs)["graphs"]
    raw = "\n".join(records(S))
    data = iter(native("obligations", [], raw))
    tables = []
    global_bins = Counter()
    junction = []
    for i, (case, n, prior) in enumerate(S):
        k, miss, m, *J = map(int, next(data).split())
        assert len(J) == 11
        junction.append(J)
        assert k == i
        G = e.graph(tuple(case))
        l = [Counter(), Counter()]
        T = []
        for _ in range(m):
            u = iter(map(int, next(data).split()))
            j, free, X, Y, z, idx = [next(u) for _ in range(6)]
            a = next(u)
            A = witness(a, 28, u, case, G)
            b = next(u)
            B = witness(b, 29, u, case, G)
            assert next(u, None) is None
            if A is not None and B is not None:
                assert A[0][:7] == B[0][:7]
            assert ((a == 7) == (X == 255)) and ((b == 7) == (Y == 255))
            if free > 28:
                assert not X
            l[j][free] += z
            global_bins[free, X, Y] += z
            T.append([j, free, X, Y, z, idx, a, A, b, B])
        assert all(
            Counter({h: count for h, count in P if h}) == R
            for (P, _), R in zip(prior, l)
        )
        assert miss == sum(t[4] for t in T if t[2] < 255 and t[3] < 255)
        tables.append([case, n, miss, T])
    assert next(data, None) is None
    return {
        "types": [[*row, z] for row, z in sorted(global_bins.items())],
        "graphs": tables,
        "junction": junction,
    }
