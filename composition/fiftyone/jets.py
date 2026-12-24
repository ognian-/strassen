"""Weighted proper trees with prescribed reading prefixes."""

from collections import Counter
from functools import cache
from itertools import product

from .common import past


def run(times, inputs):
    data = past(45, "jets")
    w = Counter(x for t in past(34, "optics")["jets"] for x in t)
    b, c = data["added"]
    a, d, P, *_ = past(49, "jets")

    def label(x):
        return sum(x & t == t for t in data["code"]) % 2

    @cache
    def solve(g, p, q):
        pure = len(set(map(label, g))) == 1
        if pure and all(k == 9 for k in p + q):
            return (
                sum(w[x] for x in g if x < 128) * max(len(p), len(q)),
                (9, len(p), len(q)),
            )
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
    # A terminal branch may be padded up to its prescribed length.

    out = []
    for u, v in (a, d, P):

        def ends(w):
            for i in range(len(w) + 1):
                yield [*w[:i], *([9] * (len(w) - i))]

        options = [audit(x, y) for x, y in product(ends(u), ends(v))]
        best = min(
            (r for r in options if r[-1]),
            key=lambda r: (sum(q.count(9) for q in r[:2]), r[-1][0]),
            default=None,
        )
        out.append([sum(bool(z[-1]) for z in options), best])

    # Optimize actual traces of those two lengths including the stop suffix.
    def words(n):
        for size in range(n + 1):
            for w in product(range(9), repeat=size):
                yield [*w, *([9] * (n - size))]

    W = []
    for u, v in product(*[words(len(w)) for w in P]):
        if u[0] != v[0]:
            continue
        row = audit(u, v)
        if row[-1]:
            W.append(
                [
                    row[-1][0],
                    sum(a != b for r, s in zip(P, (u, v)) for a, b in zip(r, s)),
                    row,
                ]
            )
    return {
        "control": log,
        "pad": out,
        "count": len(W),
        "first": min(W, default=None),
        "closest": min(W, key=lambda z: z[1::-1], default=None),
    }
