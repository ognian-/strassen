"""Common transversals of disjoint secants of the lifted sign cube."""

from itertools import product, combinations
from math import gcd
from collections import Counter
from functools import cache

pairs = list(combinations(range(5), 2))


def reduce_rows(rows):
    piv = {}
    for v in rows:
        while any(v):
            i = next(i for i, t in enumerate(v) if t)
            if i not in piv:
                g = gcd(*v) * (1 if v[i] > 0 else -1)
                piv[i] = tuple(x // g for x in v)
                break
            u = piv[i]
            v = [x * u[i] - y * v[i] for x, y in zip(v, u)]
    return tuple(piv[k] for k in sorted(piv))


def audit(weight):
    slots = [
        (1,) + p
        for p in product((1, -1), repeat=4)
        if not weight or p[0] * p[1] * p[2] * (p[3] if weight == 4 else 1) == 1
    ]

    @cache
    def tests(i, j):
        x, y = slots[i], slots[j]
        rows = []
        for t in combinations(range(5), 4):
            row = []
            for a, b in pairs:
                if a in t and b in t:
                    u, v = [k for k in t if k != a and k != b]
                    row.append(
                        (-1) ** (t.index(a) + t.index(b) - 1)
                        * (x[u] * y[v] - x[v] * y[u])
                    )
                else:
                    row.append(0)
            rows.append(row)
        return reduce_rows(rows)

    def forced(rows, units):
        return all(len(reduce_rows((*rows, x))) == len(rows) for x in units)

    unit = [tuple(int(i == j) for j in range(10)) for i in range(10)]

    @cache
    def count(n):
        if n < 2:
            return int(n == 0)
        return (n - 1) * count(n - 2) + (
            (n - 1) * (n - 2) // 2 * count(n - 3) if weight and n >= 3 else 0
        )

    covered = Counter()
    hist = Counter()
    left = []

    def visit(ids, parts, rows):
        if not ids:
            hist[len(rows), "survive"] += 1
            left.append((parts, rows))
            return
        i = ids[0]
        for n in (1, 2) if weight else (1,):
            for others in combinations(ids[1:], n):
                rest = tuple(t for t in ids[1:] if t not in others)
                if len(rest) == 1:
                    continue
                eq = reduce_rows((*rows, *(v for j in others for v in tests(i, j))))
                if len(eq) == 10:
                    covered["empty"] += count(len(rest))
                    hist[len(parts) + 1, "empty"] += 1
                    continue
                if any(forced(eq, [unit[h]]) for h in range(4)):
                    covered["kernel"] += count(len(rest))
                    hist[len(parts) + 1, "kernel"] += 1
                    continue
                if any(
                    forced(
                        eq,
                        [
                            unit[h]
                            for h, (a, b) in enumerate(pairs)
                            if a and a != k and b != k
                        ],
                    )
                    for k in range(1, 5)
                ):
                    covered["target"] += count(len(rest))
                    hist[len(parts) + 1, "target"] += 1
                    continue
                visit(rest, parts + [(i, *others)], eq)

    visit(tuple(range(len(slots))), [], ())
    assert sum(covered.values()) + len(left) == count(len(slots))
    return dict(weight=weight, covered=covered, hist=sorted(hist.items()), left=left)


def run(times, inputs):
    return [audit(w) for w in [3, 4, 0]]
