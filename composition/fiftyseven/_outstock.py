"""Signed changes of the auxiliary alphabet of word 538."""

import json
from collections import defaultdict
from itertools import combinations

from ..fiftyfour import _signed as s
from ..fiftysix import ledgercut as pen


def value(x, j):
    return s.F[s.factor(x, j) + 81 * (x >> 21)]


def combine(x, y, t):
    # The signed value x+t*y in its unique changeable factor.
    a = [i for i in range(3) if s.factor(x, i) != s.factor(y, i)]
    if len(a) != 1:
        return None
    (j,) = a
    v = tuple(i + t * k for i, k in zip(value(x, j), value(y, j), strict=True))
    if v not in s.FI:
        return None
    i = s.FI[v]
    return (
        (x & ((s.NEG - 1) ^ (127 << (7 * j))))
        | ((i % 81) << (7 * j))
        | ((i // 81) << 21)
    )


def fringe(S):
    out = defaultdict(set)
    for x, y in combinations(sorted(S), 2):
        for a, b, t in ((x, y, 1), (x, y, -1), (y, x, -1)):
            k = combine(a, b, t)
            if k is None or k in S:
                continue
            u, v, z = (a, b, k) if t == 1 else (b, k, a)
            s.axis(u, v, z)
            out[k].add((min(u, v), max(u, v), z))
    return {k: sorted(v) for k, v in sorted(out.items())}


def params():
    _, p, w = pen.instance()
    S = {x for op in w for x in op[2:]}
    vocab = pen.old.dictionary(w)
    return p, w, S, vocab


def board():
    P, _, S, V = params()
    live, protected, fixed = P
    nominal = s.source()[538]
    goal = s.history(*P, nominal)["terminal"]
    prices = json.loads(pen.old.FILE.read_text())["limited1"]
    tariff = {(a, b): z for a, b, z in prices}
    L = [
        (len(live), *live),
        (len(protected), *protected),
        (1, *nominal[0][2:]),
        *fixed,
        *s.F,
        goal,
        (len(S), *sorted(S)),
        (len(V),),
        *((x, y, tariff.get((x, y), 0)) for x, y, z in sorted(V)),
        *((x, y, 0) for trips in fringe(S).values() for x, y, _ in trips),
    ]
    return "".join(" ".join(map(str, row)) + "\n" for row in L)
