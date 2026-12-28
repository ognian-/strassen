"""Synthetic exact-action controls for the branch replication inequality."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import factorial

HIGH = 10**9


def words(m):
    """Restricted growth words label each partition uniquely."""
    if m == 1:
        yield (0,)
        return
    for p in words(m - 1):
        for j in range(2 + max(p)):
            yield p + (j,)


def orders(n):
    E = list(combinations(range(n), 2))
    N = len(E)
    U = (1 << N) - 1
    row = [sum(1 << j for j, e in enumerate(E) if i in e) for i in range(n)]
    groups = []
    for cyclic in (False, True):
        by = {}
        for i, (a, b) in enumerate(E):
            d = min(b - a, n - b + a) if cyclic else b - a
            by[d] = by.get(d, 0) | (1 << i)
        groups.append(tuple(by.values()))

    @cache
    def scans(k):
        return [(i, k & g, k & ~g) for i, g in enumerate(row) if 0 < k & g < k]

    @cache
    def cuts(k, z):
        C = [g & k for g in groups[z] if g & k]
        r = len(C)
        out = []
        for i in range(1, 1 << (r - 1)):
            a = sum(g for j, g in enumerate(C) if i >> j & 1)
            out.append((a, k ^ a))
        return r, out

    @cache
    def disagreement(i, z, a, b):
        if not a or not b:
            return int(bool(a or b))
        G = [g for g in groups[z] if g & row[i] and g & ~row[i]]
        d = sum(bool(g & a) != bool(g & b) for g in G)
        return 2 + int(0 < d < len(G))

    def quote(labels, tariff):
        H = (456 + n - 1) // n
        setup, reads, reply = [(12, 1, 1), (1, 64 * H, H), (0, 1, 0)][tariff]
        leaf = setup * ((factorial(n) - 1).bit_length() + 1)
        test = setup * ((n - 1).bit_length() + 1)
        classes = [
            sum(1 << j for j, t in enumerate(labels) if t == w) for w in set(labels)
        ]

        def simple(k):
            return any(not k & ~h for h in classes)

        @cache
        def ask(k):
            if simple(k):
                return leaf
            return (
                test
                + reads * k.bit_count()
                + min(ask(a) + ask(b) for _, a, b in scans(k))
            )

        @cache
        def send(k, z):
            if simple(k):
                return leaf
            r, p = cuts(k, z)
            return (
                setup * r
                + reply * k.bit_count()
                + min((send(a, z) + send(b, z) for a, b in p), default=HIGH)
            )

        def mix(k, z):
            r, p = cuts(k, z)
            return [
                (setup * r + reply * k.bit_count() + ask(a) + ask(b), a) for a, b in p
            ]

        pure = min(ask(U), send(U, 0), send(U, 1))
        first = pre = free = paid = HIGH
        entry = test + N * reads
        optimal = []
        for z in range(2):
            q, p = cuts(U, z)
            first = min(first, min((v for v, a in mix(U, z)), default=HIGH))
            for i, k, l in scans(U):
                for a, b in p:
                    after = sum(ask(x) for x in (a & k, b & k, a & l, b & l) if x)
                    pre = min(pre, entry + setup * q + reply * N + after)
                for left, a in [(ask(k), 0), *mix(k, z)]:
                    for right, b in [(ask(l), 0), *mix(l, z)]:
                        v = entry + left + right
                        free = min(free, v)
                        charged = v + N * reply * int(bool(a or b))
                        if charged <= paid:
                            if charged < paid:
                                optimal = []
                            optimal.append((i, z, a, b))
                            paid = charged
        typ = sorted({disagreement(*s) for s in optimal})
        if paid < min(pure, first, pre):
            assert all(t in (1, 3) for t in typ)
        chosen = optimal[0] if optimal else None
        return [
            [None if v >= HIGH else v for v in (pure, first, pre, free, paid)],
            typ,
            chosen,
        ]

    return quote


def classify(rows):
    out = []
    for t in (0, 1, 2):
        counter = Counter()
        winners = []
        for w, panels in rows:
            (p, u, v, f, y), k, _opt = panels[t]
            c = min([p] + [z for z in (u, v) if z is not None])
            counter[
                p > f if f is not None else False,
                c > f if f is not None else False,
                c > y if y is not None else False,
            ] += 1
            if y is not None and c > y:
                winners.append([w, c - y, k])
        out.append([sorted(counter.items()), winners])
    return out


def marked(n, local):
    root = (
        n // 2
        if local and n == 5
        else int((local and n == 4) or (not local and n == 5))
    )
    ans = []
    for i, j in combinations(range(n), 2):
        k = j - i
        if local:
            v = (1 + int(k != 1)) if root in (i, j) else 0
        elif root in (i, j):
            v = int(k > (2 if n == 4 else 1))
        else:
            v = 2 + int(k > (1 if n == 4 else 2))
        ans.append(v)
    return tuple(ans)


def run(times, inputs):
    from ._replyfaces import catalog

    result = []
    examples = []
    for n in range(2, 6):
        quote = orders(n)
        if n < 5:
            rows = [
                (w, [quote(w, t) for t in range(3)]) for w in words(n * (n - 1) // 2)
            ]
            assert len(rows) == {2: 1, 3: 5, 4: 203}[n]
            result.append([n, len(rows), classify(rows)])
            if n == 4:
                families = catalog(rows)
        if n >= 4:
            examples.append(
                [
                    n,
                    [
                        [w, [quote(w, t) for t in range(3)]]
                        for w in (marked(n, True), marked(n, False))
                    ],
                ]
            )
    return {"partitions": result, "examples": examples, "families": families}
