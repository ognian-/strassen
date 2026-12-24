"""Shared substitutions before separation, with padding paid at actual leaves."""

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

    def admissible(n):
        from itertools import permutations

        for k in range(n + 1):
            for x in permutations(range(9), k):
                yield [*x, *([9] * (n - k))]

    result = []
    for source in (a, d, P):
        bill = {}
        counts = Counter()
        for u, v in product(*(admissible(len(t)) for t in source)):
            if u[0] != v[0]:
                continue
            val = audit(u, v)[-1]
            if not val:
                continue
            pad = u.count(9) + v.count(9)
            spent = sum(
                x != y and y != 9
                for row, new in zip(source, (u, v))
                for x, y in zip(row, new)
            )
            saved = 0
            shared = True
            for x, y, i, j in zip(*source, u, v):
                if not shared or i == 9 or j == 9:
                    break
                assert i == j
                saved += int(i != x and j != y)
                shared = ((b ^ c) >> i) & 1 == 0
            for mode, z in enumerate([spent, spent - saved]):
                key = (mode, z, pad)
                counts[key] += 1
                value = [val[0], u, v]
                if key not in bill or value < bill[key]:
                    bill[key] = value
        nondom = []
        for (m, x, y), r in sorted(bill.items()):
            if all(
                a > x or b0 > y or q[0] > r[0]
                for (j, a, b0), q in bill.items()
                if j == m and (x, y) != (a, b0)
            ):
                nondom.append([m, x, y, *r])
        result.append(
            {
                "initial": source,
                "values": [[k, counts[k], v] for k, v in sorted(bill.items())],
                "efficient": nondom,
            }
        )
    return result
