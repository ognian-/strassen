"""Local original-list gates and maximum contrasts on two physical live cubes."""

from collections import Counter
from functools import lru_cache
from itertools import combinations

from .addressjets import old


def original():
    data = old(54, "maskreplay")
    axis = {x: i for i, row in enumerate(data["axes"]) for x in row}
    deny = {x: b for x, m, t, b in data["packets"]}
    assert axis.keys() == deny.keys()

    def legal(s):
        return all(
            axis[x] != axis[y] and not (deny[x] >> y & 1) for x, y in combinations(s, 2)
        )

    assert all(
        (deny[x] >> y & 1) == (deny[y] >> x & 1) for x, y in combinations(axis, 2)
    )
    E = data["coefficients"]
    assert all(legal(s) and 1 <= len(s) <= 3 for s, t in E)
    cases = []
    sizes = Counter()
    for x, position in axis.items():
        incoming = [
            i for i, earlier in axis.items() if earlier < position and deny[x] >> i & 1
        ]
        rows = []
        for S, fee in E:
            if x not in S:
                continue
            u = [i for i in S if i != x]
            for k in range(len({axis[i] for i in incoming}) + 1):
                for B in combinations(incoming, k):
                    if not legal(u + list(B)):
                        continue
                    rows.append([len(S) + k, S, B, fee * (-1) ** k])
                    sizes[k, len(S)] += 1
        if rows:
            h = max(t[0] for t in rows)
            cases.append(
                [
                    x,
                    h,
                    len(rows),
                    max((t for t in rows if t[0] == h), key=lambda t: abs(t[-1])),
                ]
            )
    return {
        "cases": cases,
        "sizes": sorted(sizes.items()),
        "top": max(u[1] for u in cases),
    }


def optimum(A):
    # For every block of hidden lists, the common choices are rows of A.
    m = len(A)
    assert all(len(q) == 8 for q in A)
    sums = [
        max((sum(z for i, z in enumerate(v) if S >> i & 1), j) for j, v in enumerate(A))
        for S in range(256)
    ]

    @lru_cache(None)
    def best(S, k):
        if k == 1:
            return (sums[S][0], [(sums[S][1], S)])
        p = S & -S
        q = S ^ p
        r = q
        good = []
        while True:
            x, y = sums[r | p]
            u, v = best(q ^ r, k - 1)
            good.append((x + u, [(y, r | p), *v]))
            if r == 0:
                break
            r = (r - 1) & q
        return max(good)

    full = sum(sums[1 << i][0] for i in range(8))
    regret = [
        (i, j, sums[1 << i][0] + sums[1 << j][0] - sums[1 << i | 1 << j][0])
        for i, j in combinations(range(8), 2)
    ]
    curve = []
    for k in range(1, 9):
        x, w = best(255, k)
        curve.append([x, w])
        if x == full:
            break
    return {"curve": curve, "pairs": regret, "common": m}


def live(v):
    D = v["lists"]
    assert len({str(t["incoming"]) for t in D}) == 8
    assert v["fixed_refused"] == [t["incoming"] != D[0]["incoming"] for t in D]
    before = v["bills"][:8]
    gains = []
    scripts = []
    for i, (l, r) in enumerate(zip(D, v["actual_bills_by_rank"], strict=True)):
        S = [tuple(map(tuple, x)) for x in l["offers"]]
        assert len(set(S)) == len(r) == len(S) == len(D[0]["offers"])
        assert [x - before[i] for x in r] == [x - l["original"] for x in l["local"]]
        scripts.append(S)
        gains.append([(x - before[i]) * (-1) ** (3 - i.bit_count()) for x in r])
    # Script intersection on all eight lists is a stricter installation.
    available = sorted(set.intersection(*map(set, scripts)))
    fixed = [[gains[i][scripts[i].index(x)] for i in range(8)] for x in available]
    ranks = list(zip(*gains))
    gate = [gains[0][0]] + [0] * 7
    return {
        "enable": gate,
        "lists": v["ids"],
        "common": available,
        "fixed": [optimum([[e * a for a in v] for v in fixed]) for e in [1, -1]],
        "ranks": [optimum([[e * a for a in v] for v in ranks]) for e in [1, -1]],
    }


def run(times=None, inputs=None):
    return {
        "original": original(),
        "live": [live(v) for v in old(55, "contingent")["examples"]],
    }
