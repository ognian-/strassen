"""Count minimum-cost representatives of all 54- and 108-symbol supports."""

from collections import Counter, defaultdict
from itertools import product
from math import comb

from ._priority import execute, prices


def classes():
    D = prices()[1]
    G = defaultdict(list)
    for i, row in enumerate(D):
        v = [d for d, _ in row]
        h = min(v)
        G[tuple(d - h for d in v)].append((i, h))
    T = sorted(G, key=lambda v: (-len({h for i, h in G[v]}), -len(G[v]), v))
    assert len(T) == 24
    return [(v, G[v]) for v in T]


def named(support):
    # Independent DP on occupied demand sets after each named slot.
    F = {0: (0, 1)}
    D = prices()[1]
    for j in range(9):
        nxt = {}
        for m, (v, c) in F.items():
            for i, t in enumerate(support):
                h = m | 1 << i
                z = v + D[t % 54][j][0]
                b, l = nxt.get(h, (100, 0))
                if z <= b:
                    nxt[h] = (z, c + (l if z == b else 0))
        F = nxt
    return F[(1 << len(support)) - 1]


def recover(L, t, classes):
    picks = Counter(zip(t[::2], t[1::2], strict=True))
    F = {0: []}
    for (g, r), n in sorted(picks.items()):
        slots = [i for i, h in classes[g][1] if h == r]
        options = {}
        for choice in product(range(3), repeat=len(slots)):
            if sum(choice) == n:
                options[choice.count(2)] = [
                    i + 54 * a
                    for i, k in zip(slots, choice, strict=True)
                    for a in range(k)
                ]
        F = {a + b: p + q for a, p in F.items() for b, q in options.items()}
    return sorted(F[L])


def run(times, inputs):
    V = classes()
    text = "".join(
        " ".join(map(str, [*r, len(L), *(h for _, h in L)])) + "\n" for r, L in V
    )
    log = execute("surjections", text)
    hist = [v for v in log if v[0]]
    checks = []
    for u, k, d, c, g, *row in log:
        if u:
            continue
        support = recover(d, row, V)
        assert len(set(support)) == len(support) == k and named(support) == (c, g)
        assert g == max(p[-1] for p in hist if p[:2] == [k, d])
        checks.append([support, c, g])
    table = []
    for i in range(2):
        Q = []
        for k in range(1, 10):
            H = [
                (1 << (i * (k - 2 * d)), u, v, n, m)
                for j, d, c, u, v, n, m in hist
                if j == k and (i or not d)
            ]
            x, y, z = [sum(g[0] * g[h] for g in H) for h in (1, 2, 3)]
            assert x == comb(54 * (i + 1), k)
            Q.append([x, y, z, max(g[-1] for g in H)])
        table.append(Q)
    return {"classes": V, "hist": hist, "witnesses": checks, "bySize": table}
