"""Fixed partitions, exceptional fibers and two disjoint coordinate planes."""

from collections import Counter
from fractions import Fraction as F
from functools import reduce
from itertools import combinations, product
from math import comb, log2
from operator import or_

from ._triangle import Q, S, box, decode, labels, subsets


def partitions():
    return [t for t in combinations(Q, 3) if reduce(or_, (S[q] for q in t)) == 511]


def local():
    a, b = partitions()
    assert all((S[x] & S[y]).bit_count() == 1 for x, y in product(a, b))
    g = set(a + b)
    counts = Counter()
    for t in combinations((q for q in Q if S[q].bit_count() == 3), 4):
        if reduce(or_, (S[q] for q in t)) != 511:
            continue
        if any(set(c) <= set(t) for c in (a, b)):
            continue
        edges = [(p, q) for p, q in combinations(t, 2) if (p & q).bit_count() >= 2]
        good = [(p, q) for p, q in edges if p in g and q in g]
        assert len(good) <= 1
        assert all(
            reduce(lambda a, b: a & b, triple).bit_count() < 2
            for triple in combinations(t, 3)
        )
        if good:
            assert len(edges) in (2, 3)
            assert len({x for edge in edges for x in edge if x not in g}) == 1
        else:
            assert (
                len(edges) <= 2
                or len({x for edge in edges for x in edge if x not in g}) <= 2
            )
        counts[4 - len(g & set(t)), len(edges), len(good)] += 1
    return [[*w, n] for w, n in sorted(counts.items())]


def planes(n):
    rows, cols = partitions()
    e = rows[0]
    split = n // 2
    left = [(*v, *([e] * (n - split))) for v in product(cols, repeat=split)]
    right = [(*([e] * split), *v) for v in product(cols, repeat=n - split)]
    root = (e,) * n
    free = [
        v
        for v in product(rows, repeat=n)
        if v[:split] != root[:split] and v[split:] != root[split:]
    ]

    def compatible(t):
        return all((x & e).bit_count() >= 2 for x in t)

    pairs = list(
        zip(
            [x for x in left if compatible(x)],
            [x for x in right if compatible(x)][: 2**split],
            strict=True,
        )
    )
    assert len(pairs) == 2**split
    prefix = {}
    for p, q in pairs:
        prefix[p] = prefix[q] = tuple(x & y for x, y in zip(p, q, strict=True))
    for w in left + right + free:
        prefix.setdefault(w, tuple(subsets(x, 2)[0] for x in w))
        assert all(
            p & x == p and p.bit_count() == 2 for x, p in zip(w, prefix[w], strict=True)
        )
    r = len(set(prefix.values()))
    assert r <= 3**n + 1 - 2**split
    if n <= 4:
        cover = double = 0
        for word in prefix:
            double |= cover & box(word)
            cover |= box(word)
        assert cover.bit_count() == 9**n and double == box(root)
    return {
        "copies": n,
        "parents": r,
        "leaves": len(prefix),
        "assigned_pairs": len(pairs),
        "paths": [
            [[labels(t) for t in p], [labels(t) for t in w]] for w, p in prefix.items()
        ]
        if n <= 4
        else [],
    }


def odd(n):
    rows, cols = partitions()
    e = rows[0]
    k = (n - 1) // 2
    r = tuple(product(rows, repeat=k))
    c = tuple(product(cols, repeat=k))
    origin = (e,) * k
    u, v, w, bad = map(decode, ("acd", "adf", "abe", "bce"))
    assert u in rows and v in cols
    fixed = []
    for a, h in product(r, r):
        if a == h == origin:
            continue
        family = [
            t
            for t in (rows if a != origin else cols)
            if (h != origin or t != u) and (a != origin or t != v)
        ]
        fixed.extend((t, *a, *h) for t in family)
    l = [(u, *a, *origin) for a in c]
    m = [(v, *origin, *a) for a in c]
    last = [(t, *origin, *origin) for t in (w, bad)]

    def ok(t):
        return all((x & e).bit_count() >= 2 for x in t[1:])

    pairs = list(zip([x for x in l if ok(x)], [x for x in m if ok(x)], strict=True)) + [
        last
    ]
    prefix = {}
    for x, y in pairs:
        prefix[x] = prefix[y] = tuple(
            subsets(a & h, 2)[0] for a, h in zip(x, y, strict=True)
        )
    for x in fixed + l + m + last:
        prefix.setdefault(x, tuple(subsets(t, 2)[0] for t in x))
        assert all(
            t & v == v and v.bit_count() == 2 for t, v in zip(x, prefix[x], strict=True)
        )
    parents = len(set(prefix.values()))
    assert parents <= 3**n - 2**k and len(prefix) == 3**n + 1
    if n <= 5:
        union = reduce(or_, (box(q) for q in prefix))
        assert union.bit_count() == 9**n
    return {
        "copies": n,
        "parents": parents,
        "leaves": len(prefix),
        "assigned_pairs": len(pairs),
        "paths": [
            [[labels(t) for t in p], [labels(t) for t in w]] for w, p in prefix.items()
        ]
        if n <= 3
        else [],
    }


def threshold(n):
    p = log2(4 / 3)
    k = round(n * p)
    row = [F(3**i * comb(n - i, k - i), comb(n, k)) for i in range(k + 1)]
    index = row.index(max(row))
    return [n, k, index, log2(float(row[index])) / n]


def run(times, inputs):
    z = log2(4 / 3)
    h = z * log2(3 * z) + (1 - z) * log2(1.5 * (1 - z))
    return {
        "partitions": [[labels(x) for x in t] for t in partitions()],
        "exceptional": local(),
        "odd": [odd(n) for n in (3, 5, 7)],
        "planes": [planes(n) for n in range(2, 7)],
        "type_cost": [threshold(n) for n in (20, 100, 400, 1000)],
        "p": z,
        "divergence": h,
        "excess_base": 3 * 2 ** (-h),
    }
