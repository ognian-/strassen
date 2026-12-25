"""Literal lane permutations without the recourse compression."""

from collections import Counter
from functools import cache
from itertools import permutations, product

from ..fiftythree.relays import oracle, physical, series
from .common import old
from .laneprices import execute
from .repairs import layout

FAIL = 1000


@cache
def orders(labels, names):
    return [
        p
        for p in permutations(range(len(labels)), len(names))
        if all(labels[i] in (x, "C", "W") for i, x in zip(p, names))
    ]


def distance(I, J):
    return sum(u != v for u, v in zip(I, J, strict=True))


def direct(w, h, mix):
    labels, _ = layout(mix)
    allrows = [orders(labels, w[max(0, t - h + 1) : t + 1]) for t in range(len(w))]
    prices = {}
    for loss in range(len(labels) - 1):
        nexts = None
        for t in reversed(range(len(w))):
            G = allrows[t]
            curr = {}
            for K in G:
                if loss in K:
                    continue
                if nexts is None:
                    curr[K] = [0, 0]
                else:
                    U = K[1:] if len(K) == h else K
                    once = min(
                        (a for L, (a, b) in nexts.items() if U == L[:-1]), default=FAIL
                    )
                    late = min(
                        (b + distance(U, L[:-1]) for L, (a, b) in nexts.items()),
                        default=FAIL,
                    )
                    curr[K] = [once, late]
            nexts = curr
            for P in G:
                prices[t, P, loss] = tuple(
                    min((v[k] + distance(P, I) for I, v in curr.items()), default=FAIL)
                    for k in range(2)
                )

    def solve(allowed, k):
        before = {(): 0}
        for t, G in enumerate(allrows):
            new = {}
            for P in G:
                v = before.get(P[:-1], FAIL)
                value = max([v] + [prices[t, P, loss][k] for loss in allowed])
                if value >= FAIL:
                    continue
                H = P[1:] if len(P) == h else P
                new[H] = min(new.get(H, FAIL), value)
            before = new
        return min(before.values(), default=-1)

    return labels, prices, solve


def burst():
    w = "ABABA"
    mix = (1, 1, 1)
    labels, prices, solve = direct(w, 3, mix)
    assert labels == "ABCW"
    assert solve(range(3), 0) == -1 and solve(range(3), 1) == solve([0, 2], 1) == 2
    cost = []
    for j in range(3):
        q = min(prices[0, P, j][1] for P in orders(labels, w[0]) if j not in P)
        cost.append([q, solve([j], 1)])
    assert [row[0] for row in cost] == [1, 0, 1]
    return cost


def run(times, inputs):
    w = physical()
    periodic = []
    for h, mixed, *_ in old("relays")["horizons"]:
        peak, choose = oracle(series(w, h))
        assert mixed == sum(len(set(w[j::h])) == 2 for j in range(h))
        values = [
            f
            for f in range(h)
            for a in range(h - f)
            if choose(a, h - 1 - f - a, f) is not None
        ]
        assert peak == h and min(values) == max(mixed - 1, 0)
        if h <= 13:
            H = tuple((0, 1, 0) for i in range(h)) + tuple((1, 2, 1) for i in range(h))
            _, check = oracle(H)
            assert check(0, 0, h - 1) is not None
            if h >= 2:
                assert check(0, 1, h - 2) is check(1, 0, h - 2) is None
        periodic.append([h, mixed, 2 * h - 2 + min(values)])
    data = []
    for h in range(2, 5):
        for P in product("AB", repeat=5):
            if h == 4 and P[3:] not in [("A", "B"), ("B", "A")]:
                continue
            q = "A" + "".join(P)
            data.extend(
                (h, q, (a, b, h - a - b))
                for a in range(h + 1)
                for b in range(h + 1 - a)
            )
    hist = Counter()
    for (h, q, mix), (_, _, _, (u, _), (v, _)) in zip(data, execute(data), strict=True):
        labels, _fees, check = direct(q, h, mix)
        assert [check(range(len(labels) - 1), j) for j in range(2)] == [u, v]
        hist[h, u, v] += 1
    return {"periodic": periodic, "burst": burst(), "literal": sorted(hist.items())}
