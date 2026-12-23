"""Delete one channel at exact stock four, testing every pair and triple."""

from collections import Counter, defaultdict
from itertools import combinations

from ..fortyfive.lifts import run as tables


def run(times, inputs):
    masks, rows = tables(times, inputs, 0, True, stock=4)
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

    out = Counter()
    examples = {}
    for req in pairs:
        free = [x for x in pairs if not req & x]
        # At stock four a disjoint prohibition removes exactly one choice.
        bits = [req | x for x in free]
        ids = [sum(((v >> x) & 1) << i for i, x in enumerate(bits)) for v in options]
        for (i, j, k), w in triples.items():
            a, b, c = ids[i], ids[j], ids[k]
            M = a & b & c
            for z, h in enumerate(free):
                mask = ~(1 << z)
                key = (
                    sum(bool(x & mask) for x in (a, b, c)),
                    sum(bool(x & mask) for x in (a & b, b & c, a & c)),
                    bool(M & mask),
                    bool(M),
                )
                out[key] += w
                examples.setdefault(key, [req, h, i, j, k, a, b, c])
    return dict(
        triples=sum(triples.values()),
        sets=len(options),
        hist=[[k, v, examples[k]] for k, v in sorted(out.items())],
    )
