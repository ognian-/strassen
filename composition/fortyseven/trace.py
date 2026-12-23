"""Reconstruct false joins and gate-local updates of the single-use sum."""

from random import Random

from ..fortysix.compiler import alternatives, graph, model, physical, plan, route
from .common import get, past
from .compiler import parents


def splice(prog, seed, mod=2, flag=None):
    ops = model(prog, 0)[0]
    full, L, E, V = graph(prog)
    p = list(range(1, 67))
    Random(seed).shuffle(p)
    order = sorted(p, key=lambda i: p[i - 1])

    def mark(m):
        return sum(i for i, t in L(m).items() if t == 1) % mod

    def key(m):
        return (
            tuple(min(3, L(m)[i]) for i in order if i in L(m)),
            mark(m),
            (m >> flag & 1 if flag else 0),
        )

    cur = {full: (1, [])}
    reads = 0
    for _ in range(48):
        nxt = {}
        for m, (cost, path) in cur.items():
            for i, y in E(m):
                touch = {i} | {j for j in range(1, 67) if ops[i] >> j & 1}
                h = mark(m)
                for j in touch:
                    h += j * ((L(y).get(j) == 1) - (L(m).get(j) == 1))
                assert h % mod == mark(y)
                reads += len(touch)
                n = len(L(y))
                v = cost + max(0, n - 14) + max(0, n - 15)
                if y not in nxt or v < nxt[y][0]:
                    nxt[y] = (v, path + [[m, i, y]])
        best = {}
        for y, r in nxt.items():
            t = key(y)
            if t not in best or r[0] < best[t][0]:
                best[t] = r
        cur = {y: best[key(y)] for y in nxt}
    cost, path = cur[0]
    joins = []
    for (m, i, y), (x, j, t) in zip(path, path[1:]):
        if y != x:
            assert key(y) == key(x)
            joins.append(
                [y, x, j, sorted(L(y)), sorted(L(x)), j in dict(E(y)), V(y)[2], V(x)[2]]
            )
    exact = V(full)
    assert cost <= exact[2] and (cost == exact[2] or joins)
    return [seed, cost, exact, reads, joins]


def run(times, inputs):
    z = past(45, "third")
    old = [splice(plan(z["cases"][1874][1:]), s, k) for k in (2, 4) for s in (2, 3)]
    y, x = old[0][-1][0][:2]
    bit = ((y ^ x) & -(y ^ x)).bit_length() - 1
    assert bit == 21
    flagged = [splice(plan(z["cases"][1874][1:]), s, 2, bit) for s in (2, 3)]
    data = get("eml", inputs)
    trials = []
    for j, r, _, _ in data["floors"][0]:
        if r[-1] > 81:
            continue
        e, f = data["edits"][j]
        t = next(t for g, t in parents() if list(g) == e)
        prog = next(u for g, u in alternatives(t) if list(g) == f)
        G = graph(prog)
        m, L, E, V = G
        assert list(V(m)) == r[1:]
        path = route(G)
        bills = [physical(prog, path, k) for k in (14, 15)]
        assert sum(x[0] for x in bills) == r[-1]
        trials.append([j, r, path, [x[:2] for x in bills]])
    return dict(control=old, flag=bit, flagged=flagged, trials=trials)
