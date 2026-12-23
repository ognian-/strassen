"""Independent label sets and additional inner coordinates in the two-column construction."""

from collections import Counter
from itertools import product

from ..fortynine.families import family
from ..fortynine.shapes import HOSTS


def extend(a, b, c, k, binary):
    assert 0 <= k <= min(a, c) and (not binary or k <= 2)
    terms = family(range(k) if binary else [i * i - 2 for i in range(k)])
    for i, j, h in product(range(a), range(c), range(b)):
        if h >= 2 or max(i, j) >= k:
            terms.append((("direct", i, j, h), {(i, h): 1}, {(j, h): 1}, {(i, j): 1}))
    answer = Counter()
    visits = Counter()
    begin = {}
    end = {}
    for t, (_, x, y, z) in enumerate(terms):
        for p, r in z.items():
            begin.setdefault(p, t)
            end[p] = t
            for u, l in x.items():
                for v, m in y.items():
                    if r * l * m:
                        answer[u, v, p] += r * l * m
                        visits[u, v, p] += 1
    target = {
        ((i, h), (j, h), (i, j)) for i, j, h in product(range(a), range(c), range(b))
    }
    assert {
        q: (int(x) % 2 if binary else x)
        for q, x in answer.items()
        if (x % 2 if binary else x)
    } == dict.fromkeys(target, 1)
    peak = max(sum(begin[p] <= h <= end[p] for p in begin) for h in range(len(terms)))
    shape = tuple(sorted((a, b, c)))
    return [
        [a, b, c],
        k,
        binary,
        len(terms),
        a * b * c - (b // 2) * (a // 2) * (c // 2),
        len(HOSTS[shape]) if shape in HOSTS else None,
        (a - 1) * (b - 1) * (c - 1),
        sum(visits.values()),
        sorted(Counter(visits[t] for t in target).items()),
        peak,
    ]


def run(times, inputs):
    log = []
    for a, b, c in [(2, 3, 5), (3, 3, 3), (4, 3, 5), (5, 4, 5), (7, 3, 8)]:
        for binary in (False, True):
            for k in range(min(a, c, 2 if binary else 10) + 1):
                log.append(extend(a, b, c, k, binary))
    # Reciprocal edge gains on a triangle, gauge integrability requires
    # product one for both channels.
    from fractions import Fraction

    gauges = Counter()
    for q in product([-1, 1, 2, Fraction(1, 2)], repeat=6):
        a, b, c, d, e, f = q
        gauges[a * b * c == 1, d * e * f == 1] += 1
    return {"rows": log, "gauges": sorted(gauges.items())}
