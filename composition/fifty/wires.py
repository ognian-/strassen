"""Common transversals of disjoint secants of the lifted sign cube."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import gcd, prod

pairs = list(combinations(range(6), 2))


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
        for p in product((1, -1), repeat=5)
        if (p[0] * p[1] * p[2] == 1 if weight != 6 else prod(p) == 1)
        and (weight != 44 or p[2] * p[3] * p[4] == 1)
    ]

    @cache
    def tests(i, j):
        x, y = slots[i], slots[j]
        rows = []
        for t in combinations(range(6), 4):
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

    unit = [tuple(int(i == j) for j in range(15)) for i in range(15)]

    @cache
    def count(n):
        if n < 2:
            return int(n == 0)
        return (n - 1) * count(n - 2) + (
            (n - 1) * (n - 2) // 2 * count(n - 3) if weight == 44 and n >= 3 else 0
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
        for n in (1, 2) if weight == 44 else (1,):
            for others in combinations(ids[1:], n):
                rest = tuple(t for t in ids[1:] if t not in others)
                if len(rest) == 1:
                    continue
                eq = reduce_rows((*rows, *(v for j in others for v in tests(i, j))))
                if len(eq) == 15:
                    covered["empty"] += count(len(rest))
                    hist[len(parts) + 1, "empty"] += 1
                    continue
                if any(
                    forced(
                        eq,
                        [
                            unit[h]
                            for h, (a, b) in enumerate(pairs)
                            if a not in omit and b not in omit
                        ],
                    )
                    for omit in combinations(range(6), 2)
                ):
                    covered["target"] += count(len(rest))
                    continue
                visit(rest, parts + [(i, *others)], eq)

    visit(tuple(range(len(slots))), [], ())
    assert sum(covered.values()) + len(left) == count(len(slots))
    return {
        "weight": weight,
        "covered": covered,
        "hist": sorted(hist.items()),
        "left": len(left),
        "first": left[:3],
    }


def run(times, inputs):
    return [audit(w) for w in [44, 4, 6]]
