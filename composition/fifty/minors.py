"""All ordered axis pairs up to reversal on small stored parents."""

from collections import Counter
from itertools import combinations, product
from math import prod

from ..fortynine.shapes import HOSTS, best, check, cuts, early, restrict, size
from .coupling import profile


def routes(sh, T, i, j, x, y):
    a, U = restrict(sh, T, i, x)
    b, V = restrict(sh, T, j, y)
    c, W = restrict(a, U, j, y)
    assert (c, W) == restrict(b, V, i, x)
    A = early(a, U, j, y)
    B = early(b, V, i, x)
    C = best(W)
    return c, W, (A, B, C)


def scan(sh):
    T = HOSTS[sh]
    rows = []
    for i, j in combinations(range(3), 2):
        log = Counter()
        first = {}
        for x, y in product(cuts(sh[i]), cuts(sh[j])):
            c, W, (A, B, C) = routes(sh, T, i, j, x, y)
            p, q, r = map(size, (A, B, C))
            assert r <= min(p, q)
            log[p - r, q - r] += 1
            if (p > r or q > r) and (p - r, q - r) not in first:
                check(c, min(C))
                first[p - r, q - r] = [x, y, p, q, r, profile(c, W), profile(c, min(C))]
            if best.cache_info().currsize > 25000:
                best.cache_clear()
                restrict.cache_clear()
                check.cache_clear()
        rows.append([i, j, sorted(log.items()), list(first.values())])
        best.cache_clear()
        restrict.cache_clear()
        check.cache_clear()
    return [sh, rows]


def run(times, inputs):
    from multiprocessing import Pool

    with Pool(4) as p:
        return p.map(scan, [s for s in HOSTS if prod(s) <= 27])
