"""Price vertical and horizontal travel independently with common output hubs."""

from collections import Counter
from itertools import permutations, product

from ..fortyfive.prices import run as census


def compare(pairs, triples, factors):
    out = Counter()
    first = {}
    for p, q in product(permutations(range(4)), repeat=2):

        def lines(z, common):
            ts, E = z
            rows = []
            width = 0
            for t in ts:
                x, y = factors[t]
                a = [i for i in p if x[i]]
                b = [j for j in q if y[j]]
                width += min(len(a), len(b))
                rows.append([p.index(i) for i in a] + [q.index(j) for j in b])

            def spread(L):
                return sum(abs(x - sorted(L)[len(L) // 2]) for x in L)

            if common == 1:
                rows = [sum(rows, [])]
            travel = min(
                sum(
                    spread(
                        [
                            v
                            for j, row in enumerate(rows)
                            if (tag >> j & 1) == i
                            for v in row
                        ]
                    )
                    for i in [0, 1]
                )
                for tag in range(1 << (len(rows) - 1))
            )
            return width, travel + sum(
                abs(d) * (1 + abs(p.index(i) - q.index(j))) for i, j, d in E
            )

        banks = []
        for g in (pairs, triples):
            L = sorted({(*lines(t, h), h - 1) for h in (1, 2) for t in g})
            banks.append(
                tuple(
                    t
                    for t in L
                    if not any(r != t and all(a <= b for a, b in zip(r, t)) for r in L)
                )
            )
        key = tuple(banks)
        out[key] += 1
        first.setdefault(key, [p, q])
    return [[k, out[k], first[k]] for k in sorted(out)]


def run(times, inputs):
    return census(times, inputs, compare)
