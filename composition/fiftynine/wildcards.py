"""Flexible prefixes, integral deadlines, and a stopping inequality for 539."""

import json
from collections import Counter
from functools import cache
from itertools import combinations, product
from math import comb

from .passage import common, rates
from .reserve import ceiling

REQUIRES = ("passage", "reserve")

# Each entry lists the demands handled by one physical controller role.
FOUR = ((6, 8, 10), (0, 1, 3, 9), (4, 7), (2, 5))
EIGHT = ((3,), (15, 16), (8, 10, 14), (0, 1, 4, 12), (6,), (5, 9), (11, 13), (2, 7))


def assign(banks, stages):
    # A branch only separates at the planned split, with an explicit
    # address and full optimal continuation for every role.
    if not stages:
        return {key: min(v) for key, v in banks.items()}
    at, blocks = stages[0]
    result = {}
    for part in blocks:
        group = set(part) & banks.keys()
        if not group:
            continue
        for p in sorted(
            set.intersection(*({z[: at + 1] for z in banks[h]} for h in group))
        ):
            cand = {h: {z for z in banks[h] if z[: at + 1] == p} for h in sorted(group)}
            ans = assign(cand, stages[1:])
            if ans:
                result.update(ans)
                break
        else:
            return None
    assert result.keys() == banks.keys()
    return result


def roles(z, doc, groups, private):
    cases = [k for k, s, n in doc["cases"] if s]
    F = [set(common(z, doc["limit"], {k})[1]) for k in cases]
    assert set.union(*map(set, groups)) == set(range(len(cases)))
    G = {str(i): set.intersection(*(F[x] for x in t)) for i, t in enumerate(groups)}
    if len(groups) == 4:
        G["a"] = G["2"]
        stages = [(4, ["012a3"]), (5, ["012a", "3"]), (12, ["02", "1a", "3"])]
        separate = [(5, ["012", "3"]), (6, ["0", "1", "3"]), (13, list("0123"))]
    else:
        G["a"], G["b"] = G["4"], G["5"]
        stages = [
            (3, ["01234567ab"]),
            (4, ["0", "1234567ab"]),
            (5, ["0", "12345ab", "67"]),
            (9, ["0", "1245", "3ab", "67"]),
            (10, ["0", "1245", "3ab", "6", "7"]),
            (12, ["0", "1", "245", "3ab", "6", "7"]),
            (17, ["0", "1", "2", "3", "45", "ab", "6", "7"]),
        ]
        separate = [
            (4, ["0", "1234567"]),
            (5, ["0", "12345", "67"]),
            (6, ["0", "2", "3", "67"]),
            (10, ["0", "2", "3", "6", "7"]),
            (11, ["0", "1", "2345", "6", "7"]),
            (13, ["0", "1", "2", "3", "45", "6", "7"]),
            (18, list("01234567")),
        ]
        # At time 11 the whole group 2345 can still share prefixes with some
        # of its members. Only the separation of 1 from 2345 is needed here.
    ans = assign(G, stages)
    assert ans
    for at, v in separate:
        readings = [{w[: at + 1] for i in t for w in F[private[int(i)]]} for t in v]
        assert all(not A & B for A, B in combinations(readings, 2))
    return {
        "groups": groups,
        "private": private,
        "control": sorted(ans.items()),
        "stages": stages,
        "disjoint": separate,
    }


def slots4(n, b5, b6, b13):
    total = 0
    for i in range(n + 1):
        m = max(2**i, ceiling(3**i, 1 << (b13 - b6)))
        total += comb(n, i) * ceiling(m, 1 << (b6 - b5))
    return total


def all4(cut):
    table = []
    for n in range(1, cut + 1):
        q = slots4(n, n, (3**n - 1).bit_length(), 2 * n)
        table.append([n, (q - 1).bit_length() - n, q])
    return table


def deltas(n):
    b = [0] + [(j**n - 1).bit_length() for j in range(1, 9)]
    return [1 << (b[j + 1] - b[j]) for j in range(8)]


def lower8(n):
    D = deltas(n)

    @cache
    def live(u):
        # Distinguish the positions of 4/5, and 2 versus 3 elsewhere.
        children = sum(
            comb(u, v) * 2 ** (u - v) * ceiling(2**v, D[7]) for v in range(u + 1)
        )
        return max(2**u, ceiling(children, D[6]))

    @cache
    def calls(g):
        return max(2**g, ceiling(sum(comb(g, u) * live(u) for u in range(g + 1)), D[5]))

    def split(g, f):
        m = max(2**g, ceiling(2**f * calls(g), D[4]))
        return ceiling(m, D[3])

    def first(i):
        return ceiling(sum(comb(i, g) * split(g, i - g) for g in range(i + 1)), D[2])

    return sum(comb(n, i) * first(i) for i in range(n + 1))


def weighted(n, deep):
    # Integral denominator for a uniform-in-n discount of each rounded bit.
    unit = 840**n
    w = [(1 + (m & (m - 1) == 0)) * (unit // (m**n)) for m in range(2, 9)]

    @cache
    def late(u):
        return max(
            2**u * w[4],
            sum(
                comb(u, v) * 2 ** (u - v) * max(w[5], 2**v * w[6]) for v in range(u + 1)
            ),
        )

    @cache
    def price(g):
        if not deep:
            return max(3**g * w[4], 4**g * w[5], 5**g * w[6])
        return sum(comb(g, u) * late(u) for u in range(g + 1))

    total = 0
    for i in range(n + 1):
        cnt = sum(
            comb(i, g) * max(w[1], w[2] << g, w[3] << i, price(g) << (i - g))
            for g in range(i + 1)
        )
        total += comb(n, i) * max(w[0], cnt)
    return total, 2 * unit


def limit(deep):
    lo, hi = 0, 128
    while lo + 1 < hi:
        test = (lo + hi) // 2
        a, b = weighted(test, deep)
        if a > 4 * b:
            hi = test
        else:
            lo = test
    r = [weighted(n, deep) for n in (lo, hi)]
    assert r[0][0] <= 4 * r[0][1] and r[1][0] > 4 * r[1][1]
    return [hi, r]


ROUTE = {
    "14": "11",
    "24": "11",
    "34": "33",
    "41": "22",
    "42": "02",
    "43": "33",
    "44": "2233",
    "114": "01",
    "124": "00",
    "134": "33",
    "141": "02",
    "142": "02",
    "143": "11",
    "144": "1111",
    "214": "00",
    "224": "01",
    "234": "22",
    "241": "00",
    "242": "02",
    "243": "11",
    "244": "2222",
    "314": "44",
    "324": "55",
    "334": "66",
    "341": "44",
    "342": "44",
    "343": "77",
    "344": "7777",
    "411": "04",
    "412": "44",
    "413": "55",
    "414": "0000",
    "421": "04",
    "422": "00",
    "423": "55",
    "424": "0004",
    "431": "26",
    "432": "66",
    "433": "77",
    "434": "2666",
    "441": "0000",
    "442": "0000",
    "443": "7777",
    "444": "00000000",
}


def flex(g, f):
    # At n=4 there is no intervening bit between swaps 13 and 18.
    # Record which positions are 1 for the mandatory separation at 11.
    by = Counter()
    for word in product(range(1, 6), repeat=g):
        flag = tuple(i for i, j in enumerate(word) if j == 1)
        if max(word) > 3:
            label = "".join(str(min(j, 4)) for j in word)
            j = int("".join(str(t - 4) for t in word if t >= 4), 2)
            v = int(ROUTE[label][j])
        else:
            v = sum((t == 3) << i for i, t in enumerate(reversed(word)))
        block = f"{v:0{g}b}"
        assert all(
            t >= 4 or int(t == 3) == int(k) for t, k in zip(word, block, strict=True)
        )
        by[block, flag] += 1
    counts = Counter()
    for (p, flag), k in by.items():
        counts[p] += ceiling(k, 2)
    s = sum(ceiling(2**f * ceiling(x, 2), 4) for x in counts.values())
    return ceiling(s, 2)


def upper8(n, move=False):
    D = deltas(n)
    blocks = []

    @cache
    def level11(z):
        return ceiling(
            sum(comb(z, y) * ceiling(2**y, D[7]) for y in range(z + 1)), D[6]
        )

    @cache
    def level10(x, z):
        return ceiling(2**x * level11(z), D[5])

    def level6(x, z, f):
        return ceiling(2**f * level10(x, z), D[4])

    def level5(g, f):
        m = ceiling(sum(comb(g, x) * level6(x, g - x, f) for x in range(g + 1)), D[3])
        if n == 4 and move and g in [2, 3]:
            m = min(m, flex(g, f))
        return m

    for i in range(n + 1):
        row = [level5(g, i - g) for g in range(i + 1)]
        blocks.append(
            [row, ceiling(sum(comb(i, g) * p for g, p in enumerate(row)), D[2])]
        )
    q = sum(comb(n, i) * v for i, (_, v) in enumerate(blocks))
    level11.cache_clear()
    level10.cache_clear()
    return q, blocks if move else None


def run(times, inputs):
    z = rates()
    p = json.loads((inputs / "passage.json").read_text())["joint"]
    budget = json.loads((inputs / "reserve.json").read_text())
    four = roles(z, p[0], FOUR, [6, 1, 4, 2])
    eight = roles(z, p[1], EIGHT, [3, 15, 8, 1, 6, 5, 13, 2])
    four["price"] = all4(budget[0]["threshold"])
    eight["limit"] = [limit(t) for t in [False, True]]
    stop = eight["limit"][-1][0]
    table = []
    for n in range(1, stop + 1):
        lo = lower8(n)
        hi = upper8(n)[0]
        if n <= 7:
            assert hi == budget[1]["finite"][n - 1][3]
        if n == 4:
            eight["frozen"] = hi
            hi, details = upper8(n, True)
            eight["flex"] = details
        assert lo <= hi
        table.append([n, (lo - 1).bit_length() - n, (hi - 1).bit_length() - n, lo, hi])
    eight["price"] = table
    return {"four": four, "eight": eight}
