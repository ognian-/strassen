"""Two ones. Explicit panels and short-arc obstructions, checked through 256."""

from collections import Counter
from itertools import combinations
from math import ceil

from ..fortyseven.common import get

LOWER = (0, 2, 5, 0, 1, 0)


def panel(n, a):
    if n % 6 == 4 and a == 5:
        return [*range(1, n - 3, 6), *range(9, n, 6)]
    u = [p + 1 for p in range(n - 1) if p % 6 == (a + 1) % 6]
    v = [p + 1 for p in range(n - 2) if p % 6 == (a + 2) % 6]
    return [0] + u[:-1] + v[:-1]


def lower(n, masks):
    a = LOWER[n % 6]
    one, two = masks[a, 1], masks[a, 2]
    allm = one + two
    assert sum(allm) == sum(1 << j for j in range(n) if any(x >> j & 1 for x in allm))
    assert len(one) + len(two) - 2 == (n - 2) // 3
    d = (n + 4) // 6
    if n % 6 == 3:
        A, B = masks[4, 1], masks[4, 2]
        assert len(A) == len(B) == d
        assert sum(x.bit_count() for x in A + B) == sum(A + B).bit_count()
    else:
        assert len(masks[3 if n % 6 == 0 else a, 1]) == d + 1
    return [a, len(one), len(two)]


def marked(n):
    k = n // 2
    if n % 4:
        return list(range(0, n - 1, 2))
    return list(range(0, k, 2)) + list(range(k + 1, n, 2))


def fixed(n):
    powers = [pow(2, j, 9) for j in range(n)]
    logarithm = {x: i for i, x in enumerate(powers[:6])}
    if n < 6:
        logarithm = {pow(2, i, 9): i for i in range(6)}
    panels = [sum(1 << i for i in panel(n, a)) for a in range(6)]
    assert max(map(int.bit_count, panels)) == (n - 2) // 3
    counts = Counter()
    masks = {(a, m): [] for a in range(6) for m in (1, 2)}
    found = set()
    bundled = set()
    mark = sum(1 << i for i in marked(n))
    assert mark.bit_count() == n // 2
    for p, q in combinations(range(n), 2):
        a = logarithm[(3 * powers[p] + powers[q]) % 9]
        d = q - p
        counts[a, d] += 1
        # The short gap is on slots p+1,...,q, or on its complement.
        b = (1 << (q + 1)) - (1 << (p + 1))
        if 2 * d > n:
            b ^= (1 << n) - 1
        if 2 * d == n:
            b = 0
        m = min(d, n - d)
        if m <= 2:
            masks[a, m].append(b)
        if 2 * d != n:
            key = (a, m, b & panels[a])
            assert key not in found
            found.add(key)
        # One occupied answer gives the other endpoint exactly.
        if not mark & ((1 << p) | (1 << q)):
            key = (m, b & mark)
            assert key not in bundled
            bundled.add(key)
    assert max(counts.values()) <= (n + 4) // 6
    return [
        n,
        len(found),
        lower(n, masks),
        [p.bit_count() for p in panels],
        max(counts.values()),
        len(bundled),
    ]


def check_length(archive, n):
    _, v, _ = archive["byLength"][n - 1]
    result = {}
    for l, a in v.items():
        w = [(f, d) for s, f, d, count in a["prices"] if s == 2]
        f, d = map(max, zip(*w, strict=True))
        result[l] = (f, d)
    assert all(
        result[l] == (max(1, (n - 2) // 3), (n + 4) // 6)
        for l in ("gap", "displacement", "both")
    )
    return [n, result]


def run(times, inputs):
    data = get("incomingcuts", inputs)
    bare = get("rootprices", inputs)
    for n in range(3, 17):
        _, v, _ = bare["byLength"][n - 1]
        for label, f, d in (
            ("together", n // 2, n // 2),
            ("stem", n - 2, n - 2),
            ("separate", None, min(n - 2, ceil(n / 2))),
        ):
            p = v[label]["worst"][2][1]
            assert (f is None or f == p[1]) and d == p[3]
    return {
        "small": [check_length(data, n) for n in range(4, 17)],
        "verified": [fixed(n) for n in range(5, 257)],
    }
