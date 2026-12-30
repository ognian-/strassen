"""The fixed binary stream needed for all the dated 539 recoveries."""

import json
from functools import cache
from math import comb, lcm

REQUIRES = ("passage",)


def ceiling(a, b):
    return (a + b - 1) // b


def early(n, k, last):
    # First b bits by the first split, the rest before the next split.
    for b in range(n, last + 1):
        need = sum(
            comb(n, i) * ceiling((k - 1) ** i, 1 << (last - b)) for i in range(n + 1)
        )
        if need <= 1 << b:
            return b
    raise AssertionError


def bound(k, n, uniform=False):
    sizes = range(2, k + 1)
    if uniform:
        unit = lcm(*sizes) ** n
        denom = 2 * unit
        weights = [unit // (m**n) * (1 + (m & (m - 1) == 0)) for m in sizes]
    else:
        bits = [(m**n - 1).bit_length() for m in sizes]
        denom = 1 << bits[-1]
        weights = [denom >> b for b in bits]
    num = 0
    terms = 1
    for i in range(n + 1):
        num += terms * max(weights)
        terms = terms * (n - i) // (i + 1)
        weights = [w * (m - 1) for w, m in zip(weights, sizes, strict=True)]
    return num, denom


def threshold(k, price):
    def over(n):
        a, b = bound(k, n, True)
        return a > price * b

    lo, hi = 0, 1
    while not over(hi):
        lo, hi = hi, hi * 2
    while lo + 1 < hi:
        test = (lo + hi) // 2
        if over(test):
            hi = test
        else:
            lo = test
    return hi


def shape(row):
    # The parent needing two children at each change. Reindex its other
    # children in place to track the types of product vertices.
    routes = row["nested"]
    cells = [list(range(len(routes)))]
    splits = []
    for date, block in row["witnesses"]:
        new = []
        for j, c in enumerate(cells):
            groups = {}
            for i in c:
                groups.setdefault(tuple(routes[i][: date + 1]), []).append(i)
            if len(groups) > 1:
                assert len(groups) == 2
                splits.append(j)
            new.extend(groups.values())
        cells = new
        assert len(new) == len(block)
    assert len(splits) == len(routes) - 1
    return splits


def need(splits, n):
    # Number of first-date codewords in a fixed menu. A word includes all n
    # boards. Collapse all parent words with the same multiplicities.
    k = len(splits) + 1
    b = [0] + [(j**n - 1).bit_length() for j in range(1, k + 1)]

    @cache
    def slots(freq):
        j = len(freq)
        if j == k:
            return 1
        a = splits[j - 1]
        z = freq[a]
        s = sum(
            comb(z, y) * slots(freq[:a] + (y, z - y) + freq[a + 1 :])
            for y in range(z + 1)
        )
        if j == 1:
            return s
        return ceiling(s, 1 << (b[j + 1] - b[j]))

    used = slots((n,))
    slots.cache_clear()
    return used


def run(times, inputs):
    z = json.loads((inputs / "passage.json").read_text())
    docs = []
    for p in z["joint"][:2]:
        shape0 = shape(p)
        k = len(p["nested"])
        price = (k - 2).bit_length()
        width = (k - 1).bit_length()
        cut = threshold(k, 1 << (price - 1))
        first = []
        for n in range(1, 21):
            a = n * width
            x = early(n, k, a)
            y = early(n, k, a + 1)
            assert x == a and y == n + (n > 1)
            first.append([n, x, y])
        finite = []
        for n in range(1, 41 if k == 4 else 8):
            a, d = bound(k, n)
            cheap = (ceiling(a, d) - 1).bit_length()
            used = need(shape0, n)
            upper = (used - 1).bit_length() - n
            assert cheap <= upper <= price
            finite.append([n, cheap, upper, used])
        docs.append(
            {
                "k": k,
                "splits": shape0,
                "threshold": cut,
                "transition": [
                    list(map(str, bound(k, n, True))) for n in (cut - 1, cut)
                ],
                "first": first,
                "uniform": price,
                "finite": finite,
            }
        )
    return docs
