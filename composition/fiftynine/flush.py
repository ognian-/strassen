"""Check universal mixed-mode phase intervals against every optimal exit."""

import json
from functools import cache
from itertools import combinations
from os.path import commonprefix

from ..fiftyseven.pending import Chart, liv

REQUIRES = ("phasecarry",)


def layers(m):
    C = Chart(m, True)
    h = liv.head(m)
    W = len(h)
    data = h + (255,) * 4

    def edges(s, i, a):
        for w in C.widths:
            if i + w <= len(s):
                for k, b in enumerate(C.A[a]):
                    yield i + w, b, liv.word(C.S[a][1], True, s[i : i + w], k)

    @cache
    def body(s, a):
        if not s:
            return 0
        return min(len(p) + body(s[j:], c) for j, c, p in edges(s, 0, a))

    def pad(e, k, a):
        return body((255,) * k + liv.ENDS[m][e], a)

    # Test at k=5..8 against 1..4. Larger k have all initial options
    # inside the pad and obey the same width-four recurrence.
    for e in range(2):
        for k in range(5, 9):
            for a in range(C.n):
                assert pad(e, k, a) == pad(e, k - 4, a) + 35

    @cache
    def best(i, a, e):
        if i >= W:
            return (pad(e, len(data) - i, a), ("",))
        opts = [
            (len(v) + z, v, p)
            for j, b, v in edges(data, i, a)
            for z, p in [best(j, b, e)]
        ]
        d = min(t[0] for t in opts)
        return d, tuple(v + y for z, v, p in opts if z == d for y in p)

    @cache
    def shortest(i, a):
        if i >= W:
            return 0
        return min(len(v) + shortest(j, b) for j, b, v in edges(data, i, a))

    return best, shortest


def directory(types, w):
    from functools import reduce
    from operator import or_

    vectors = [tuple((r + b) % w < d for b, d in types) for r in range(w)]
    pairs = list(combinations(vectors, 2))
    hits = [
        sum(1 << j for j, (x, y) in enumerate(pairs) if x[i] != y[i])
        for i in range(len(types))
    ]
    full = reduce(or_, hits, 0)
    for k in range(len(types) + 1):
        for B in combinations(range(len(types)), k):
            if reduce(or_, (hits[i] for i in B), 0) == full:
                return [len(set(vectors)), k, [types[i] for i in B]]
    raise AssertionError


def run(times, inputs):
    S = json.loads((inputs / "phasecarry.json").read_text())
    out = []
    intervals = set()
    for m, charts, *_ in S["modes"]:
        best, shortest = layers(m)
        for skip, (rows, *_) in enumerate(charts):
            for s, _, opt, R, costs, _, _, plans in rows:
                assert R == 1 and len(plans[0]) == 1
                _, stop, pair, two = plans[0][0]
                (x, X), (y, Y) = [best(skip, s, e) for e in range(2)]
                assert [x, y] == opt
                c = max(len(commonprefix([v, u])) for v in X for u in Y)
                b = shortest(skip, s)
                assert stop == 5 - skip and b == len(pair)
                assert c == len(commonprefix([pair, *two]))
                d = b - c
                assert costs == [int((r + b) % 8 < d) for r in range(8)]
                intervals.add((b, d))
                out.append([m, skip, s, b, c, len(X), len(Y)])
    return {
        "visits": out,
        "widths": [directory(sorted(intervals), w) for w in range(1, 18)],
    }
