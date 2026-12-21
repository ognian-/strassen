"""Lift an actual blind direction and price a nonzero mark."""

import json
from itertools import combinations

from ..twentyeight import clocks as c
from ..twentyeight import fox as f


def lift(hi, hj, k, m):
    den, B = f.x.x.eliminate(list(map(list, zip(*(hi + hj)))), list(range(6)))
    u, w = [
        f.x.old.mv([r[k] for r in B[a : a + 3]], plane)
        for a, plane in [(0, hi), (3, hj)]
    ]
    assert all(x + y == den * int(i == k) for i, (x, y) in enumerate(zip(u, w)))
    if not all(min(z) > 0 or max(z) < 0 for z in [u, w]):
        return None
    t = 1 if min(u) > 0 else -1
    h = 1 if min(w) > 0 else -1
    u = [x * t for x in u]
    w = [x * h for x in w]
    v = [x * 2 + t * int(i == m) for i, x in enumerate(w)]
    z = [x * 2 - h * int(i == m) for i, x in enumerate(u)]
    assert min(u + w + v + z) > 0

    def product(a, b):
        return [
            sum(a[i] * b[j] for i, j in {(r - 1, s - 1), (s - 1, r - 1)})
            for r, s in f.x.f.MONOMIALS
        ]

    q = [x - y for x, y in zip(product(u, v), product(w, z))]
    assert sum(map(abs, q)) == den
    return [u, v, w, z, q]


def run(times, inputs):
    panel = json.loads((inputs / "fox.json").read_text())
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    bank = f.bank() + [[int(j == i) for j in range(21)] for i in [0, 15]]
    examples = []
    for a, b in combinations(range(3), 2):
        for j, (r, s) in enumerate(f.x.f.MONOMIALS):
            ls = [i for i, h in enumerate(bank) if h[j]]
            if len(ls) > 4:
                continue
            for k, m in sorted({(r, s), (s, r)}):
                v = lift(planes[a], planes[b], k - 1, m - 1)
                if v:
                    assert [i for i, h in enumerate(bank) if f.x.x.dot(h, v[-1])] == ls
                    examples.append([a, b, ls, j, v])
    hit = []
    closed = []
    unknown = []
    for i, (a, b, ls, rank) in enumerate(panel["exceptions"]):
        if any((a, b) == (x, y) and set(g) <= set(ls) for x, y, g, _, _ in examples):
            hit.append(i)
            continue
        # A positive diagonal combination gives two nonreal points.
        done = False
        if rank == 439:
            for j, k in combinations([0, 6, 11, 15, 18, 20], 2):
                kept = [r for l, r in enumerate(bank) if l not in ls]
                pair = next(((r[j], r[k]) for r in kept if r[j] * r[k] < 0), None)
                if not pair:
                    continue
                h, z = pair
                if any(z * r[j] != h * r[k] for r in kept):
                    continue
                u, v = [f.x.f.MONOMIALS[t][0] - 1 for t in (j, k)]
                den, B = f.x.x.eliminate(
                    list(map(list, zip(*(planes[a] + planes[b])))), list(range(6))
                )
                assert all(
                    any(
                        B[x][u] * B[y][v] != B[x][v] * B[y][u]
                        for x, y in combinations(range(t, t + 3), 2)
                    )
                    for t in (0, 3)
                )
                closed.append([i, u, v, h, z])
                done = True
                break
        if not done:
            unknown.append(i)
    assert any(g == [0, 1, 8, 9] for a, b, g, j, v in examples)
    bounds = []
    for ids, q, *_ in c.get("clocks", c.XXV)["compressed"]["five"]:
        M = max(abs(t) for r in q for t in r)
        a, b, d, e, h, g = q
        assert e[0] * e[1] > 0 and c.discrim(e, h, g)[0] > 0
        bounds.append([ids, min(map(abs, e)), M])
    return dict(
        examples=examples, positive=hit, closed=closed, open=unknown, clocks=bounds
    )
