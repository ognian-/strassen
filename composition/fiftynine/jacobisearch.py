"""Count deletion graphs under relabeling and price the first real swap."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import factorial, gcd

from ..fiftyseven.movement import read


def census(n, t):
    """The color of edge ij is the bit set of all feasible hole sets."""
    V = tuple(range(t))
    edges = tuple(combinations(V, 2))
    loc = {e: k for k, e in enumerate(edges)}
    keep = tuple(tuple(i for i in V if i not in e) for e in edges)
    stars = tuple(tuple(k for k, e in enumerate(edges) if i in e) for i in V)
    slots = tuple((1 << r) - (1 << l) for l in range(n) for r in range(l + 1, n + 1))

    @cache
    def holes(jobs):
        if not jobs:
            return 1 << ((1 << n) - 1)
        R = holes(jobs[:-1])
        out = 0
        while R:
            H = (R & -R).bit_length() - 1
            R &= R - 1
            for b in live(H & slots[jobs[-1]]):
                out |= 1 << (H ^ b)
        return out

    def live(s):
        while s:
            yield s & -s
            s &= s - 1

    def rearrange(U):
        for P in product(*(permutations(block) for block in U)):
            p = sum(P, ())
            yield tuple(loc[tuple(sorted((p[i], p[j])))] for i, j in edges)

    perms = cache(lambda U: tuple(rearrange(U)))
    orbit = {}
    hist = Counter()
    lookup = {}
    example = []
    for jobs in combinations_with_replacement(range(len(slots)), t):
        colors = tuple(holes(tuple(jobs[i] for i in K)) for K in keep)
        per = {}
        for i, F in enumerate(stars):
            s = tuple(sorted(colors[j] for j in F))
            per.setdefault(s, []).append(i)
        blocks = tuple(tuple(per[k]) for k in sorted(per))
        if all(len(x) == 1 for x in blocks):
            key = tuple(colors[i] for i in perms(blocks)[0])
            mult = 1
        else:
            codes = [tuple(colors[i] for i in p) for p in perms(blocks)]
            key = min(codes)
            mult = codes.count(key)
        if key in orbit:
            assert orbit[key] == mult
        else:
            orbit[key] = mult
            hist[mult] += 1
            profile = tuple(sorted((k, len(v)) for k, v in per.items()))
            if profile in lookup:
                if not example:
                    example = [lookup[profile], jobs]
            else:
                lookup[profile] = jobs
    return {
        "n": n,
        "t": t,
        "stars": len(lookup),
        "example": example,
        "count": sum(factorial(t) // v for v in orbit.values()),
        "orbits": len(orbit),
        "aut": sorted(hist.items()),
    }


def forced():
    from ..fiftyfive import oddmotion as om
    from ..fiftyseven._defect import Dual, Repairs
    from ..fiftysix import highroute as hr

    old = read("erased", 57)
    plans = read("movement", 58)["erasures"]
    sites, C, _, _ = om.rows(8)
    rows = {om.mask(t): tuple(map(int, C[i])) for i, t in enumerate(sites)}
    dual = Dual(hr.trail(hr.FIRST, rows, 13)[0])
    S = Repairs(dual, rows)
    summary = []
    for z, b in zip(old["ends"], plans, strict=True):
        order, h = tuple(z["order"]), z["height"]
        forced = b["layers"][1][2]
        assert not set(forced).intersection(b["layers"][2][3])

        def check(w, order=order, h=h):
            p, g = order, h
            cols = []
            for j in w:
                _, p, g, v = next(c for c in S.children(p, g) if c[0] == j)
                cols.append((v.values[3], v.values[11]))
            return cols

        def test(cols):
            return gcd(*(a * d - b * c for (a, b), (c, d) in combinations(cols, 2)))

        assert test(check(b["both"])) == 2
        for i, w in enumerate(b["single"]):
            assert gcd(*(a[i] for a in check(w))) == 1
        for j in forced:
            _, p, g, v = next(x for x in S.children(order, h) if x[0] == j)
            col = (v.values[3], v.values[11])
            one = [[], []]
            for k, _, _, w in S.children(p, g):
                for i, u in enumerate((w.values[3], w.values[11])):
                    if gcd(col[i], u) == 1:
                        one[i].append(k)
            assert all(one) and not set(one[0]).intersection(one[1])
            hist = Counter()
            witness = []
            for k, r, i, x in S.children(p, g):
                for l, q, t, y in S.children(r, i):
                    for m, _, _, u in S.children(q, t):
                        cols = [col, *[(a.values[3], a.values[11]) for a in (x, y, u)]]
                        d = test(cols)
                        hist[d] += 1
                        if d == 2 and not witness:
                            witness = [j, k, l, m]
            if not witness:
                witness = [j, j, *b["both"]]
            vec = check(witness)
            assert test(vec) == 2
            summary.append(
                {
                    "first": j,
                    "one": one,
                    "det": sorted(hist.items()),
                    "path": witness,
                    "projections": vec,
                }
            )
        S.children.cache_clear()
    return summary


def run(times, inputs):
    levels = [census(n, t) for n, t in ((4, 4), (5, 4), (5, 5), (6, 5))]
    assert [z["count"] for z in levels[:3]] == [8873, 47719, 515007]
    return {"levels": levels, "physical": forced()}
