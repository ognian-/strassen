"""Weighted proper trees with prescribed reading prefixes."""

from collections import Counter
from functools import cache
from itertools import product

from .common import old, past


def run(times, inputs):
    data = past(45, "jets")
    w = Counter(x for t in past(34, "optics")["jets"] for x in t)
    b, c = data["added"]
    a, d, P, *_ = old("jets")

    def label(x):
        return sum(x & t == t for t in data["code"]) % 2

    @cache
    def solve(g, p, q):
        pure = len(set(map(label, g))) == 1
        if pure and not p and not q:
            return (0, ())
        if b in g and not p or c in g and not q:
            return None
        opts = []
        for i in range(9):
            if (p and p[0] != i) or (q and q[0] != i):
                continue
            f = frozenset(x for x in g if x >> i & 1)
            if not f or f == g:
                continue
            A, B = [
                solve(h, p[1:] if b in h else (), q[1:] if c in h else ())
                for h in (f, g - f)
            ]
            if A and B:
                opts.append(
                    (sum(w[x] for x in g if x < 128) + A[0] + B[0], (i, A[1], B[1]))
                )
        return min(opts, default=None)

    def audit(u, v):
        z = solve(frozenset(w) | {b, c}, tuple(u), tuple(v))
        return [u, v, z]

    log = [audit(*L) for L in (a, d, P)]
    extra = []
    for j in (0, 1):
        for i, t in product(range(len(P[j]) + 1), range(9)):
            Q = [p[:] for p in P]
            Q[j].insert(i, t)
            row = audit(*Q)
            if row[-1]:
                extra.append(row)
    return [log, len(extra), min(extra, key=lambda t: t[-1][0], default=None)]
