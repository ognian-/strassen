"""A change of orientation chosen by the other boards' moves at swap ten."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from math import comb

from .passage import common, rates
from .wildcards import EIGHT, assign, ceiling, deltas

REQUIRES = ("wildcards", "passage")


def physical(p):
    z = rates()
    keys = [k for k, q, w in p["cases"] if q]
    F = [set(common(z, p["limit"], {h})[1]) for h in keys]
    # Repeat the roles in both orientations. v chooses the second initial
    # orientation for 1, x and y exchange the earlier two marked answers.
    B = [(15, 16), (1, 4, 14), (0, 8, 10, 12), (6,), (5, 9)]
    G = {
        t: set.intersection(*(F[i] for i in g))
        for t, g in zip(
            "01234567abvxyzcdl",
            list(EIGHT) + list(EIGHT[4:6]) + B + B[3:5],
            strict=True,
        )
    }
    stages = [
        (3, ["01234567abvxyzcdl"]),
        (4, ["0", "1234567abvxyzcdl"]),
        (5, ["0", "12345abvxyzcdl", "67"]),
        (9, ["0", "1245ydl", "3abvxzc", "67"]),
        (10, ["0", "1245", "3ab", "6", "7", "vxzc", "ydl"]),
        (12, ["0", "1", "245", "3ab", "6", "7", "v", "xzc", "ydl"]),
        (17, ["0", "1", "2", "3", "45", "ab", "6", "7", "v", "x", "zc", "y", "dl"]),
    ]
    chosen = assign(G, stages)
    assert chosen
    checks = [
        (5, [[3], [12, 14, 15, 5, 6], [13, 2]]),
        (6, [[1], [8]]),
        (10, [[12], [14, 15], [2], [13]]),
        (10, [[12, 14, 15, 5, 6], [2], [13]]),
        (11, [[15], [12, 14, 5, 6]]),
        (13, [[12], [14], [5, 6]]),
        (18, [[5], [6]]),
    ]
    for date, blocks in checks:
        cells = [{w[: date + 1] for k in cell for w in F[k]} for cell in blocks]
        assert all(not a & b for a, b in combinations(cells, 2))
    return {
        "stages": stages,
        "checks": checks,
        "words": sorted(chosen.items()),
        "roles": B,
    }


def alias_bound(n):
    D = deltas(n)

    @cache
    def L(u):
        return sum(
            comb(u, v) * 2 ** (u - v) * ceiling(2**v, D[7]) for v in range(u + 1)
        )

    @cache
    def price(g):
        # Base legal slots in each group at swap ten. With j X's the
        # positions of the 1's have 2**j possible sets.
        P = sum(comb(g, j) * max(2**j, D[5]) for j in range(g + 1))
        w = Z = 0
        for j in range(g, -1, -1):
            m = comb(g, j)
            w += m * max(0, ceiling(L(g - j), D[6]) - 2 ** (g - j))
            w -= m * max(0, D[5] - 2**j)
            Z = max(w, Z)
        return ceiling(P + Z, D[5])

    def config(g, h):
        return ceiling(max(2**g, ceiling(2**h * price(g), D[4])), D[3])

    def q(i):
        return ceiling(sum(comb(i, g) * config(g, i - g) for g in range(i + 1)), D[2])

    return sum(comb(n, i) * q(i) for i in range(n + 1))


def movement(n, pack):
    D = deltas(n)

    @cache
    def intervals(u):
        # Slots counted at 13, binned by the possible X count at 10.
        Q = [ceiling(2**v, D[7]) for v in range(u + 1)]
        tail = [0] * (u + 1)
        out = []
        for l in range(u, -1, -1):
            need = 0
            z = comb(u, l)
            for b in range(l, u + 1):
                need += z * comb(u - l, b - l) * Q[b - l]
                tail[b] += need
                out.append((l, b, ceiling(tail[b], D[6])))
        return out

    @cache
    def loads(g):
        W = [2**i for i in range(g + 1)]
        for s in range(g, -1, -1):
            u = g - s
            val = [comb(u, x) for x in range(u + 1)]
            for l, b, amt in intervals(u):
                need = amt - sum(val[l : b + 1])
                if need <= 0:
                    continue
                for z in range(l, b + 1) if pack else ():
                    j = s + z
                    free = ((-W[j]) % D[5]) // comb(j, s)
                    if free:
                        x = min(free, ceiling(need, comb(u, z)))
                        W[j] += x * comb(j, s)
                        Q = x * comb(u, z)
                        val[z] += Q
                        need -= Q
                    if need <= 0:
                        break
                if need > 0:
                    x = ceiling(need, comb(u, l))
                    W[s + l] += x * comb(s + l, s)
                    val[l] += x * comb(u, l)
            # Verify the Hall interval inequalities with all rounded capacities.
            assert all(sum(val[l : b + 1]) >= a for l, b, a in intervals(u))
        return [ceiling(v, D[5]) for v in W]

    @cache
    def f(g, j):
        return loads(g)[j]

    @cache
    def polynomials(sizes):
        # Weight distributions of independently reversed groups.
        if not sizes:
            return (((1,), 1),)
        t = sizes[-1]
        pool = Counter()
        for P, a in polynomials(sizes[:-1]):
            for j in range(t // 2 + 1):
                v = comb(t, j) * (1 + (j != t - j))
                Q = [0] * (len(P) + t)
                for x, k in enumerate(P):
                    Q[x + j] += k
                    Q[x + t - j] += k
                pool[tuple(Q)] += v * a
        return tuple(pool.items())

    def cyc(g, h):
        pop = 0
        size = tuple(sorted([g // h + (j < g % h) for j in range(h)]))
        for pol, a in polynomials(size):
            pop += a * ceiling(sum(x * f(g, j) for j, x in enumerate(pol) if x), D[4])
        return pop

    @cache
    def F(g, z, j):
        return sum(comb(z, k) * f(g, k + j) for k in range(z + 1))

    @cache
    def config(g, h):
        # All choices are physical. The average only selects which ones to try.
        naive = sum(comb(g, j) * ceiling(2**h * f(g, j), D[4]) for j in range(g + 1))
        mean = sum(comb(g, j) * 2**h * f(g, j) for j in range(g + 1))
        avg = 2**g * ceiling(mean, 2**g * D[4])
        anti = (
            sum(
                comb(g, j) * ceiling(2 ** (h - 1) * (f(g, j) + f(g, g - j)), D[4])
                for j in range(g + 1)
            )
            if h
            else naive
        )
        got = min(naive, anti)
        for z in range(1, min(g, h) + 1):
            need = sum(
                comb(g - z, j) * ceiling(2 ** (h - z) * F(g, z, j), D[4])
                for j in range(g - z + 1)
            )
            got = min(got, need << z)
        if h and avg < got and g <= 34:
            got = min(got, cyc(g, h))
        return ceiling(got, D[3])

    def q(i):
        return ceiling(sum(comb(i, g) * config(g, i - g) for g in range(i + 1)), D[2])

    Q = sum(comb(n, i) * q(i) for i in range(n + 1))
    for fn in (loads, intervals, f, config, polynomials):
        fn.cache_clear()
    return Q


def run(times, inputs):
    result = json.loads((inputs / "wildcards.json").read_text())["eight"]
    doc = physical(json.loads((inputs / "passage.json").read_text())["joint"][1])
    table = []
    for n, a, b, x, y in result["price"]:
        if a == b:
            continue
        L = alias_bound(n)
        assert L >= x
        if L > 4 * 2**n:
            table.append([n, L, [], 3, 3])
            continue
        prices = []
        for pack in (n in (40, 45, 48, 53), n not in (40, 45, 48, 53)):
            prices.append(movement(n, pack))
            if prices[-1] <= 4 * 2**n:
                break
        assert min(prices) >= L
        table.append([n, L, prices, 2, (min(prices) - 1).bit_length() - n])
    doc["table"] = table
    return doc
