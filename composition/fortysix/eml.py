"""Price final reads in four neighbouring cut graphs and rebuild the lower bounds."""

from random import Random

from .common import get
from .compiler import graph, plan


def replay(G, seed):
    full, live, edges, value = G
    p = list(range(1, 67))
    Random(seed).shuffle(p)
    order = sorted(p, key=lambda i: p[i - 1])
    keys = ("plain", "parity", "mod3", "mod4", "mod5", "mod8", "sum", "last", "all")
    cur = {full: [(1, 0, 1)] * len(keys)}
    sizes = [1] * len(keys)
    for _ in range(48):
        nxt = {}
        for m, costs in cur.items():
            for i, z in edges(m):
                n = len(live(z))
                a = max(0, n - 14)
                b = max(0, n - 15)
                prev = nxt.setdefault(z, [(999,) * 3] * len(keys))
                for j, (x, y, t) in enumerate(costs):
                    r, s, u = prev[j]
                    prev[j] = (min(r, x + a), min(s, y + b), min(u, t + a + b))
        best = [{} for _ in keys]
        words = {}
        for m, costs in nxt.items():
            L = live(m)
            h = tuple(min(L[i], 3) for i in order if i in L)
            U = tuple(i for i, v in L.items() if v == 1)
            marks = (
                0,
                sum(U) % 2,
                *(sum(U) % k for k in (3, 4, 5, 8)),
                sum(U),
                U,
                tuple(L),
            )
            words[m] = [(h, w) for w in marks]
            for j, (w, (a, b, c)) in enumerate(zip(words[m], costs)):
                r, s, t = best[j].get(w, (999,) * 3)
                best[j][w] = (min(r, a), min(s, b), min(t, c))
        for j, t in enumerate(best):
            sizes[j] += len(t)
        cur = {m: [t[w] for t, w in zip(best, ws)] for m, ws in words.items()}
    return [sizes, cur[0]]


def run(times, inputs):
    z = get("third")
    result = []
    from ..thirtyfour.compiler import model

    ids = (1873, 1874, 1879, 1880)
    ops = [model(plan(z["cases"][j][1:]), 0)[0] for j in ids]
    common = []
    mask = sum(1 << i for i in ops[0])
    while mask:
        i = next(
            i for i in ops[0] if mask >> i & 1 and all(not (d[i] & mask) for d in ops)
        )
        common.append(i)
        mask ^= 1 << i
    for j in ids:
        prog = plan(z["cases"][j][1:])
        G = graph(prog)
        m, L, edges, V = G
        exact = V(m)
        assert list(exact) == z["records"][str(j)][2][-1][1:]
        data = [replay(G, k) for k in (2, 3)]
        floors = [
            [max(r, s) for r, s in zip(a, b)] for a, b in zip(data[0][1], data[1][1])
        ]
        assert all(all(x <= y for x, y in zip(f, exact)) for f in floors)
        ref = common
        reads = []
        for i in ref:
            y = m ^ 1 << i
            reads.append([i, sorted(L(m).keys() - L(y).keys())])
            m = y
        if j == 1873:
            base = reads
        divergence = next(
            ([k, a, b] for k, (a, b) in enumerate(zip(base, reads)) if a != b), None
        )
        result.append([j, exact, floors, divergence, len(reads), data])
    return dict(order=common, rows=result)
