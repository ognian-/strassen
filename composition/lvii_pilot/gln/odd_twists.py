"""Exact maximal failed observation sets on odd cyclic phases."""

from collections import Counter, defaultdict
from itertools import combinations, product


def expected(n):
    assert n >= 3 and n % 2 == 1
    grid = list(product(range(n), repeat=2))
    ans = set()
    for c in range(n):
        for f in (
            lambda a, b: a,
            lambda a, b: b,
            lambda a, b: a + b,
            lambda a, b: a - b,
        ):
            ans.add(sum(1 << j for j, (a, b) in enumerate(grid) if f(a, b) % n == c))
    count = 0
    for j, (a, b) in enumerate(grid):
        for i, k in grid:
            if i and k and (i + k) % n and (i - k) % n:
                r = ((a + i) % n) * n + (b + k) % n
                s = ((a - i) % n) * n + (b - k) % n
                ans.add((1 << j) | (1 << r) | (1 << s))
                count += 1
    return ans, count


def actual(n):
    inputs = list(product(range(n), repeat=3))
    pairs = defaultdict(int)
    for j, (A, B) in enumerate(product(range(n), repeat=2)):
        buckets = defaultdict(list)
        for i, (a, b, c) in enumerate(inputs):
            obs = tuple(
                sorted(
                    (
                        (a + A + B) % n,
                        (b - A - B) % n,
                        (c + A - B) % n,
                        (a + b - c - A + B) % n,
                    )
                )
            )
            buckets[obs].append(i)
        for loc in buckets.values():
            for pair in combinations(loc, 2):
                pairs[pair] |= 1 << j
    # every two different labels can agree at 0,1,2 positions without being maximal
    return Counter(pairs.values())


def check(n):
    maximal, steps = expected(n)
    pairs = actual(n)
    assert maximal <= pairs.keys()
    for m in set(pairs) - maximal:
        assert m.bit_count() <= 2 or any(
            m & t == m for t in maximal if t.bit_count() == n
        )
    assert all(t.bit_count() in {3, n} for t in maximal)
    hist = Counter()
    for key, v in pairs.items():
        hist[key.bit_count()] += v
    return {
        "period": n,
        "arrays": n**3,
        "directions": steps,
        "maximal": len(maximal),
        "pairs_by_equal_slots": dict(sorted(hist.items())),
    }


def run():
    return {"odd": [check(n) for n in (3, 5, 7, 9, 11, 15)]}
