"""Exact AND vs fixed input budget for the twelve forced selectors."""

from collections import Counter

from ..fiftythree.receipts import frequencies
from ..fiftythree.selector import supports
from ._gates import minimum
from .common import old


def forced(s, i, j, floor):
    L, R = supports(frequencies(s), i, j)
    assert all(511 - v in g for g in (L, R) for v in g)
    conflicts = {x ^ y for x in L for y in R}
    possible = [S for S in range(512) if all(S & x for x in conflicts)]
    frontier = []
    price = 4
    tried = []
    for S in sorted(possible, key=lambda x: (x.bit_count(), x)):
        stop = price - 1
        tried.append([S, stop])
        u = minimum(L, R, S, stop)
        if u:
            frontier.append(u)
            price = u[0]
            if price == floor:
                break
    assert frontier and price == floor
    return [
        s,
        i,
        j,
        sorted(Counter(x.bit_count() for x in possible).items()),
        tried,
        frontier,
    ]


def run(times, inputs):
    log = []
    for s, i, j, _, v, *_ in old("products"):
        floor = len(v[1]) if v else 2
        log.append(forced(s, i, j, floor))
    return log
