"""Every disjoint compulsory and forbidden pair with three prices."""

from collections import Counter, defaultdict
from itertools import combinations

from ..fortyfive.lifts import run as tables


def run(times, inputs):
    masks, rows = tables(times, inputs, 0, True)
    options = list(masks)
    by = defaultdict(list)
    for (p, a, b, d), entries in rows:
        for flags, k in entries:
            by[d, flags].append((p, k))
    triples = Counter()
    for L in by.values():
        for q in combinations(L, 3):
            if len({x for x, y in q}) == 3:
                triples[tuple(sorted(y for x, y in q))] += 1
    union = 0
    for v in options:
        union |= v
    n = (union.bit_length() - 1).bit_length()
    pairs = [(1 << i) | (1 << j) for i, j in combinations(range(n), 2)]
    out = []
    for req in pairs:
        choices = [
            v
            for v in range(req, union.bit_length())
            if v & req == req and v.bit_count() == 3 and union >> v & 1
        ]
        M = sum(1 << x for x in choices)
        # Exact stock three cannot contain two disjoint pairs.
        count = sum(1 for x in pairs if not req & x)
        hits = Counter()
        for (i, j, k), w in triples.items():
            a, b, c = (options[t] & M for t in (i, j, k))
            if a and b and c:
                hits[bool(a & b & c)] += w
        out.append([req, count, choices, hits[True], hits[False]])
    return dict(n=n, patterns=len(rows), triples=sum(triples.values()), tests=out)
