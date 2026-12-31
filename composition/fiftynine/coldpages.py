"""Advice about positive read fees and about the order on a shared latch."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise
from math import comb

from ..fiftysix import mixbank as A
from ..fortyseven.common import past


def prices():
    W = A.groups()[0][2]
    base = next(
        r
        for r in past(56, "mixbank")["policies"]
        if r["train"] == 2 and r["cap"] == 1488 and r["menu"] == "mixed"
    )
    P = {tuple(s) for s in base["pages"]}

    @cache
    def walk(k, d=""):
        if k[:2] in P:
            return 1
        e = A.kids(k)
        if len(e) == 2 and d:
            return 1 + walk(e[int(d[0])], d[1:])
        return 1 + sum(walk(a, d) for a in e)

    size = A.OVERHEAD + 8 * ((sum((3**m).bit_length() * 3**s for m, s in P) + 7) // 8)
    basecost = A.price(W, P, [])[-1]
    assert (size, basecost) == (1368, 235607)
    # Exact additional bytes, number of charged hits -> saving without surcharge.
    G = [{} for _ in range(16)]
    G[0][0] = 0, ()
    for k, q in sorted(W.items()):
        n = walk(k)
        if q < 2 or n < 2:
            continue
        forks = A.tree(k)[-1]
        s = forks[-1][0] if forks else ""
        bids = [((35 + (3 ** k[0]).bit_length() + 7) // 8, 0, 1)]
        for t in (5, 6):
            w = s[: 8 * t - 35]
            if len(w) > max(0, 8 * t - 43):
                bids.append((t, int("1" + w, 2), walk(k, w)))
        for j in range(15, 4, -1):
            for t, a, c in bids:
                g = q * (n - c) - n
                if j < t or g <= 0:
                    continue
                for h, (z, old) in G[j - t].items():
                    if z + g > G[j].get(h + q, (0,))[0]:
                        G[j][h + q] = z + g, (*old, (*k, a))
    D = past(57, "movement_calendar")["directory"]
    result = []
    for B in (1424, 1488):
        offers = []
        record = -1
        values = {}
        for j, R in enumerate(G[: 1 + (B - size) // 8]):
            for h, (z, T) in R.items():
                values[h] = max(values.get(h, (0, 0, ())), (z, j, T))
        for h, (z, j, T) in sorted(values.items()):
            if z <= record:
                continue
            record = z
            offers.append([h, basecost - z, j, T])
        bills = [n for b, v, p, n, *_ in D["rows"] if v and B == b]

        def gap(k, p, offers=offers, bills=bills):
            h, g, *_ = offers[k]
            return g + p * h - bills[p]

        assert len(bills) == 10 and all(
            min(gap(i, p) for i in range(len(offers))) == 0 for p in range(10)
        )

        @cache
        def common(a, b, offers=offers, gap=gap):
            return min((max(gap(k, a), gap(k, b)), k) for k in range(len(offers)))

        profiles = []
        checked = set()
        for r in range(1, 11):

            def evaluate(cuts):
                edges = (0, *cuts, 10)
                chain = [[a, b - 1, *common(a, b - 1)] for a, b in pairwise(edges)]
                return max(z[2] for z in chain), chain

            value, plan = min(
                evaluate(cuts) for cuts in combinations(range(1, 10), r - 1)
            )
            profiles.append([value, plan])
            for a, b, _, i in plan:
                checked.add(i)
            if value == 0:
                break
        for i in sorted(checked):
            h, g, _, T = offers[i]
            n, v, q, _, _ = A.price(W, P, T)
            credit = sum(A.tree(k[:3])[0] - walk(k[:3]) for k in T)
            assert q == h and n + v - credit == g
            assert n - credit == sum(comb(*p) for p in P) + sum(walk(k[:3]) for k in T)
        result.append({"cap": B, "bills": bills, "offers": offers, "menus": profiles})
    return result


def latch():
    from itertools import product

    rows = {}
    for mode, calls in past(55, "privatelatch")["transient"].items():
        T = []
        for r in calls:
            price = min(Q(v["prefix"]) for v in r["plain"].values())

            def cost(s, x, y, r=r):
                a = r["private"][s]
                return Q(a["pulse"]) + x * a["checks"] + y * a["reuse"]

            for x, y in product(range(2), repeat=2):
                assert all(
                    cost(s, x, y) > cost("four", x, y)
                    for s in r["private"]
                    if s != "four"
                )
            A0 = r["private"]["four"]
            T.append([price - cost("four", 0, 0), A0["checks"], A0["reuse"]])

        def saving(x, y, T=T):
            g = [d - x * h - y * u for d, h, u in T]
            value = sum(max(0, t) for t in g) - max(0, sum(g))
            return value, g

        # The difference is convex on each side of the common line.
        d, h, u = map(sum, zip(*T, strict=True))
        assert 0 < d < min(h, u)
        points = [(Q(x), Q(y)) for x, y in product(range(2), repeat=2)]
        points.extend([(d / h, Q(0)), (Q(0), d / u)])
        rows[mode] = {
            "lines": T,
            "all": [d, h, u],
            "max": max([saving(x, y)[0], x, y, saving(x, y)[1]] for x, y in points),
            "middle": [saving(Q(1, 2), 0), saving(0, Q(1, 2))],
        }
    return rows


def run(times, inputs):
    return {"readers": latch(), "pages": prices()}
