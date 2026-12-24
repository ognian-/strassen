"""Installation, dissemination and palette limits."""

import functools
import operator
from collections import Counter
from itertools import combinations, product

from ..fortyeight.transport import run as match
from .common import cover, past


def traffic():
    hist = Counter()
    for group in past(49, "menus")["motion"]:
        for j, s, n, _, rows, core in group:
            (a, b), same = [t for t in rows if len(t) > 1]
            assert [a, b] == same and (a ^ b).bit_count() == 1
            for ban in range(14):
                if a ^ b == 1 << ban:
                    hist["disconnected"] += 1
                    continue
                k = next(
                    i
                    for i in range(14)
                    if i != ban
                    and a ^ b != 1 << i
                    and a ^ (1 << i) not in core
                    and b ^ (1 << i) not in core
                )
                walk = [a, a ^ (1 << k), b ^ (1 << k), b]
                assert len(set(walk)) == 4
                for relay, delay in product(range(4), range(10)):
                    hist[
                        "wait"
                        if 2 + delay < 4 + 2 * relay
                        else "tie"
                        if delay == 2 + 2 * relay
                        else "detour"
                    ] += 1
    return hist


def paths():
    L = past(49, "paths")
    D = [[[v - b for v, b in zip(row, low)] for row in rows] for _, rows, low, _ in L]
    winners = []
    for p in product(range(2), repeat=5):
        h = (0, *p)
        score = min(
            (max(cost), sum(cost), q)
            for q in product(range(3), repeat=2)
            if (
                cost := functools.reduce(
                    operator.iadd, (g[q[z]] for g, z in zip(D, h)), []
                )
            )
        )
        winners.append([h, score])
    # Determine the two equal-and-opposite constraints on any lottery.
    return {
        "binary": [x for x in winners if not x[1][0]],
        "losses": sorted({t for g in D for t in zip(*g)}),
    }


def code():
    rules = list(
        product(((0, 3), (1, 3), (2, 3), (0, 4), (1, 4), (2, 4), (3, 4)), (0, 1))
    )
    counts = Counter()
    for S in combinations(rules, 3):

        def read(C, S=S):
            return all((C[i] == C[j]) == e for (i, j), e in S)

        ans = next(
            (
                k
                for k in (2, 3, 4)
                if any(read((0, 1, 0, *p)) for p in product(range(k), repeat=2))
            ),
            5,
        )
        ids = [0, 1, 0, 3, 4]
        for (i, j), e in S:
            if e:
                ids = [ids[i] if z == ids[j] else z for z in ids]
        E = [(ids[i], ids[j]) for (i, j), e in S if not e] + [(ids[0], ids[1])]
        V = sorted(set(ids))
        val = next(
            (
                k
                for k in range(2, 5)
                if any(
                    all(p[V.index(a)] != p[V.index(b)] for a, b in E)
                    for p in product(range(k), repeat=len(V))
                )
            ),
            5,
        )
        assert ans == val
        counts[ans] += 1
    return counts


def arm():
    hist = Counter()
    for request, fee in product((2, 3), range(4)):
        options = {}
        for q in product((2, 3, 4), repeat=3):
            for t in product(range(2), repeat=3):
                if sum(t) > 1 or len(set(zip(q, t))) < 3:
                    continue
                for wait in range(3):
                    if sum(t) and not t[wait]:
                        continue
                    cost = (
                        sum(set(q) - {4})
                        + sum(t)
                        + fee * sum(x != y for x, y in zip(q, (2, 3, request)))
                    )
                    key = tuple(sorted(set(q)))
                    options.setdefault(key, {}).setdefault(wait, []).append(
                        (cost, q, t)
                    )
        for mode in ("open", "hidden", "after"):

            def quote(G, mode=mode):
                if mode == "open":
                    return sum(min(G[j])[0] for j in range(3)) if len(G) == 3 else 999
                if mode == "hidden":
                    return 3 * min(
                        [x for row in G.values() for x, q, t in row if not sum(t)]
                        + [999]
                    )
                return 3 * max(min(w)[0] for w in G.values()) if len(G) == 3 else 999

            costs = {k: quote(g) for k, g in options.items()}
            for price in range(9):
                bill = min((v + 3 * price * (4 in k), k) for k, v in costs.items())
                hist[mode, price, bill[1]] += 1
    return sorted(hist.items())


def run(times, inputs):
    result = match(times, inputs, True)
    R = []
    for n in (2, 3):
        cases = []
        for a, b, _, pairs, s, t in result["rows"]:

            def masks(A):
                return Counter(min(x, x ^ 11) for x in A)

            cases.append(
                {
                    P
                    for P in combinations(range(b), n)
                    if masks([x for i, x in enumerate(t) if i not in P]) <= masks(s)
                }
            )
        R.append(
            [n, list(map(len, cases)), cover(cases), len(set.intersection(*cases))]
        )
    return {
        "traffic": traffic(),
        "paths": paths(),
        "arms": arm(),
        "palette": code(),
        "omission": R,
    }
