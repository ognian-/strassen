"""Polynomial over F2 on the original ten source bits."""

from itertools import combinations
from .common import get


def run(times, inputs):
    edges = get("optics")["jets"]
    pivots = {}
    log = []
    for degree in range(1, 11):
        for subset in combinations(range(10), degree):
            mask = sum(1 << j for j in subset)
            v = sum(
                ((x & mask == mask) ^ (y & mask == mask)) << i
                for i, (x, y) in enumerate(edges)
            )
            terms = {mask}
            while v:
                k = v.bit_length() - 1
                if k not in pivots:
                    pivots[k] = v, terms
                    break
                u, s = pivots[k]
                v ^= u
                terms ^= s
        v = (1 << len(edges)) - 1
        g = set()
        for i, (z, t) in sorted(pivots.items(), reverse=True):
            if v >> i & 1:
                v ^= z
                g ^= t
        if not v:
            assert all(
                sum((x & m == m) ^ (y & m == m) for m in g) % 2 for x, y in edges
            )
            log.append([degree, len(pivots), sorted(g), []])
            break
        # A linear functional killing the column span and taking 1 on target.
        k = v.bit_length() - 1
        y = 1 << k
        for i, (z, t) in sorted(pivots.items()):
            if (z & y).bit_count() % 2:
                y |= 1 << i
        assert y.bit_count() % 2 and all(
            (z & y).bit_count() % 2 == 0 for z, t in pivots.values()
        )
        log.append(
            [degree, len(pivots), [], [i for i in range(len(edges)) if y >> i & 1]]
        )
    return log
