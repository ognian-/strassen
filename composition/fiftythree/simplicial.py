"""Verify every indispensable set of comparisons on individual vertices."""

import json
from itertools import combinations

from ._priority import assemble, execute
from .orders import features, first


def minimal(rows):
    # Deleting one generator can preserve the current closure and
    # change the profile. A deletion preserving a profile stays safe
    # for every superset, so prune only the latter case.
    C = features(rows, 108)
    M = {0: (1 << len(rows)) - 1}
    cases = []
    sizes = []
    hist = [[0] * 6 for _ in rows]
    hist[0][0] = 1
    while M:
        T = {}
        now = 0
        for s, a in M.items():
            for i in range(s.bit_length(), 108):
                z = a & C[i]
                if z == a:
                    continue
                q = s | (1 << i)
                w = s
                fresh = (z & -z) != (a & -a)
                while w:
                    r = w & -w
                    t = M.get(q ^ r, 0)
                    if not t or t == z:
                        break
                    fresh &= (z & -z) != (t & -t)
                    w -= r
                if w:
                    continue
                T[q] = z
                h = first(z)
                if fresh:
                    hist[h][q.bit_count()] += 1
                    now += 1
                cases.append(
                    [h, q.bit_count(), *(k for k in range(i + 1) if q >> k & 1)]
                )
        sizes.append([len(T), now])
        M = T
    assert hist == [r[5:] for r in rows]
    return cases, sizes


def individual(rows):
    from ..fortyeight.links import word

    G, _B, _W, _, P, K, Y = assemble()
    V = sorted(G)
    edges = [[i, j] for i, j in combinations(range(len(V)), 2) if V[i] in G[V[j]]]
    assert len(edges) == 6830
    data = [[len(edges)], *edges]
    for m in (1, 9):
        for j in range(len(K)):
            p = P[Y.index(j)]

            def rank(i, m=m, p=p):
                t = V[i]
                return tuple(p.index(u) for u in word(t)), t[0] != m, t[0]

            data.append(sorted(range(len(V)), key=rank, reverse=True))
    data.append([len(rows)])
    data.extend(r[:5] for r in rows)
    return data


def run(times, inputs):
    S = json.loads((inputs / "orders.json").read_text())
    rows = S["classes"]
    refs = individual(rows)
    cases, sizes = minimal(rows)
    text = "".join(" ".join(map(str, row)) + "\n" for row in refs + cases)
    check = execute("simplicial", text)
    assert check[1][2] == len(cases)
    return {"orderSets": sizes, "physical": check, "stableTest": 108 * len(rows)}
