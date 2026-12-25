"""Exact price of physical lookahead when the signed projection still permits 28."""

from collections import Counter
from itertools import pairwise

from ..fortyfive.exchange import e
from ..fortyseven.common import get
from .cores import native
from .obligations import records
from .silence import SIG, atlas, earliest


def census():
    _, _, I, F, D = atlas()
    pop = {tuple(I): 1}
    audit = []
    for k in range(1, 29):
        z = Counter()
        for s, n in pop.items():
            for t in SIG:
                q = tuple(
                    sorted(v for v in (F(i, t) for i in s) if len(D[v]) == 28 - k)
                )
                if q:
                    z[q] += n
        pop = z
        audit.append([k, len(z), sum(z.values()), sorted(Counter(map(len, z)).items())])
    return audit


def unpack(G, g, r, n):
    t = []
    for _ in range(n - 1):
        r, i = divmod(r, 5)
        t.append(i)
    p = [g["root"]]
    for j in [r - 1, *reversed(t)]:
        u = [x for x in G[p[-1]] if len(p) < 2 or x != p[-2]]
        assert 0 <= j < len(u)
        p.append(u[j])
    assert p[0] not in p[1:]
    return p


def run(times, inputs):
    S = get("silence", inputs)["graphs"]
    guide = get("obligations", inputs)["junction"]
    words = census()
    assert words[-1][2] == get("separations", inputs)["one"]
    raw = "\n".join(records(S))
    data = iter(native("lookahead", [], raw))
    tables = []
    global_bins = [[Counter() for _ in range(27)] for _ in (0, 1)]
    num = [0] * 27
    good = [0] * 27
    for (case, n, prior), J in zip(S, guide, strict=True):
        g = e.graph(tuple(case))
        adj = [[] for _ in range(429)]
        for a, b, q in e.edges(tuple(case)):
            adj[a].append(b)
        T = []
        for i in range(27):
            line = iter(map(int, next(data).split()))
            k, size, total, success, end = (next(line) for _ in range(5))
            assert k == i + 1 and size == words[i][1]
            assert success == end if k == 27 else not end
            if k == 6:
                assert total == sum(J[1:4]) and success == total - J[7]
            if k == 7:
                assert [total, success] == J[4:6]
            num[i] += total
            good[i] += success
            R = []
            for j in range(2):
                h, r = next(line), next(line)
                distribution = [next(line) for _ in range(h + 1)]
                assert sum(distribution) == total - success
                global_bins[j][i].update(dict(enumerate(distribution)))
                if h < 0:
                    R.append([[], []])
                    continue
                P = unpack(adj, g, r, k)
                W = tuple(g["labels"][a, b][case[2]] for a, b in pairwise(P))
                assert min(earliest(W))[0] == 28 - k
                R.append([distribution, P])
            assert next(line, None) is None
            T.append([k, total, success, *R])
        tables.append([case, T])
    assert next(data, None) is None
    aggregate = []
    for i in range(27):
        r = [i + 1, num[i], good[i]]
        for j in (0, 1):
            C = global_bins[j][i]
            r.append([C[h] for h in range(1 + max(C, default=-1))])
        aggregate.append(r)
    return {"words": words, "counts": aggregate, "graphs": tables}
