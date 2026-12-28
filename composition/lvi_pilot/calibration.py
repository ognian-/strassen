"""Dyadic slope contacts, composable cuts and the closed LV switch gain."""

from collections import Counter, defaultdict
from itertools import combinations
from math import isqrt

from ..fiftyfive.returndigits import reading, unit_powers


def valuation(x, n):
    """Truncated 2-adic valuation, including a zero residue."""
    return min(n, (x & -x).bit_length() - 1) if x else n


def gain(n):
    """Real parts of actual closed paths, with the last departure pair worth 1."""
    phases = unit_powers(n)
    marks = [(j, j + 1) for j in range(n)]
    base = reading(0, n, marks, phases)[0]
    q = 1 << n
    scale = reading(q // 2, n, marks, phases)[0] - base
    assert scale % q == 0
    inverse = pow(scale // q, -1, q)
    out = []
    for x in range(q):
        word = int(f"{x:0{n}b}"[::-1], 2)
        value = reading(word, n, marks, phases)[0] - base
        assert value % q == 0
        out.append((value // q) * inverse % q)
    return out


def chart(n):
    """The same chart computed directly from the contracting quadratic root."""
    q = 1 << n
    r = 1
    for _ in range((n + 1) // 2):
        r = (1 + 4 * r * r) % q
    assert (r - 1 - 4 * r * r) % q == 0
    out = [0]
    for j in range(n):
        d = pow(2 * r, j, q)
        out += [(x + d) % q for x in out]
    return out


def defects(n):
    f = chart(n)
    q = 1 << n
    add = mul = 0
    for x, u in enumerate(f):
        for y, v in enumerate(f):
            assert valuation(u - v, n) == valuation(x - y, n)
            lost = valuation(f[(x + y) % q] - u - v, n)
            assert lost == min(n, 3 + valuation(x & y, n))
            add += lost < n
            bad = f[x * y % q] != u * v % q
            if n == 5:
                assert bad == (x % 4 == y % 4 == 3)
            mul += bad
    return {"bits": n, "pairs": q**2, "add_failures": add, "multiply_failures": mul}


def lengths(f, x, k):
    n = len(f).bit_length() - 1
    row = []
    for lag in range(1, k):
        a = 1 + (1 << lag)
        t = valuation(f[a * x % len(f)] - f[a % len(f)] * f[x % len(f)], n)
        assert t == min(n, 3 + valuation(x & (x << lag), n))
        row.append(t)
    return tuple(row)


def support(f, x, k):
    n = len(f).bit_length() - 1
    out = 0
    for s, t in enumerate(lengths(f, x, k), 1):
        if t < n:
            out |= (1 << (t - 3)) | (1 << (t - 3 - s))
    return out


def prime_masks():
    """Resample the actual six records at the LV addresses by trial division."""
    records = [
        (2050, 562),
        (2055, 438),
        (2060, 1480),
        (2070, 1506),
        (2050, 1548),
        (2055, 1356),
    ]
    words = []
    for r, j in records:
        x = 0
        for i in range(10):
            a = (2 * r - 1) ** 2 + j + 4 * r * i // 5
            if all(a % d for d in range(2, isqrt(a) + 1)):
                x |= 1 << i
        words.append(x)
    return words


def rotations(x):
    for j in range(10):
        yield ((x << j) | (x >> (10 - j))) % 1024


def basis():
    # Orbit representatives and integral coordinates from campaign55_ulamodd.md.
    reps = [
        "01235",
        "01236",
        "01245",
        "01246",
        "01247",
        "01256",
        "01346",
        "01357",
        "01358",
        "01367",
    ]
    columns = [
        {7: 1, 8: -1, 9: -1},
        {0: 1, 3: -1, 5: -1},
        {3: 1, 4: -1, 5: -1, 6: -1, 8: -1, 9: 1},
        {0: 1, 1: -1, 2: -1, 5: 1, 7: -1, 8: -1},
    ]
    rows = {}
    for i, rep in enumerate(reps):
        for sign in (-1, 1):
            word = sum(1 << (sign * int(j) % 10) for j in rep)
            for x in rotations(word):
                assert x not in rows
                rows[x] = [sign * col.get(i, 0) for col in columns]
    return rows


def histogram(rows, readings, lags, n):
    bins = defaultdict(lambda: [0] * 4)
    for x, row in rows.items():
        key = tuple(min(n, readings[x][s - 1]) for s in lags)
        bins[key] = [a + b for a, b in zip(bins[key], row, strict=True)]
    return bins


def det(rows):
    if not rows:
        return 1
    return sum(
        (-1) ** i * x * det([r[:i] + r[i + 1 :] for r in rows[1:]])
        for i, x in enumerate(rows[0])
    )


def witness():
    words = prime_masks()
    pop = Counter(y for x in words[:3] for y in rotations(x))
    pop.subtract(y for x in words[3:] for y in rotations(x))
    rows = basis()
    assert pop == Counter({x: v[0] for x, v in rows.items()})
    prefix = Counter()
    for x, w in pop.items():
        prefix[x % 128] += w
    assert not any(prefix.values())
    f = chart(13)
    readings = {x: lengths(f, x, 10) for x in rows}
    for s in range(1, 10):
        assert not any(any(r) for r in histogram(rows, readings, [s], 13).values())
    panels = []
    for lags, n, cells, index in [
        ([1, 3], 11, [(4, 8), (5, 8), (6, 9), (10, 7)], 1),
        ([1, 2], 11, [(4, 9), (4, 10), (8, 5), (11, 5)], 2),
        ([1, 2], 12, [(4, 9), (4, 10), (5, 11), (8, 9)], 1),
    ]:
        bins = histogram(rows, readings, lags, n)
        minor = [bins[c] for c in cells]
        assert abs(det(minor)) == index
        if index == 2:
            assert all((a + c + d) % 2 == 0 for a, _, c, d in bins.values())
        panels.append(
            {
                "lags": lags,
                "bits": n,
                "bins": list(map(list, cells)),
                "minor": minor,
                "index": index,
            }
        )
    return {"words": words, "prime_records_per_side": 30, "panels": panels}


def run():
    old = [0]
    for n in range(1, 14):
        f = gain(n)
        assert f == chart(n) and len(set(f)) == 1 << n
        assert all(y % len(old) == old[x % len(old)] for x, y in enumerate(f))
        old = f
    for k in range(2, 13):
        f = chart(k + 3)
        for x in range(1 << k):
            assert support(f, x, k) == (x if x.bit_count() >= 2 else 0)
        assert support(chart(k + 2), 1 + (1 << (k - 1)), k) == 0
    pair = [[0, 1, 4, 10, 12, 17], [0, 1, 8, 11, 13, 17]]
    assert all(
        sorted(b - a for a, b in combinations(s, 2)) == [*range(1, 14), 16, 17]
        for s in pair
    )
    assert [min(b + 3 for a, b in combinations(s, 2) if b - a == 4) for s in pair] == [
        7,
        20,
    ]
    return {
        "physical_paths": (1 << 14) - 2,
        "pair_tests": [defects(n) for n in range(1, 10)],
        "support_checks": (1 << 13) - 4,
        "homometric": pair,
        "prime_test": witness(),
    }
