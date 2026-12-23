"""Price vertical and horizontal travel independently with common output hubs."""

from collections import Counter
from fractions import Fraction as F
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

            if common:
                rows = [sum(rows, [])]
            return width, sum(map(spread, rows)) + sum(
                abs(d) * (1 + abs(p.index(i) - q.index(j))) for i, j, d in E
            )

        for shared in [False, True]:
            A, B = [sorted(set(lines(t, shared) for t in g)) for g in [pairs, triples]]

            def price(g, x):
                return min(a * x + b for a, b in g)

            assert shared or price(A, 1) < price(B, 1)
            # Strict reversal iff one triple line is below every pair.
            win = []
            for h, k in B:
                lo = F(0)
                hi = None
                for a, b in A:
                    if a == h:
                        if k >= b:
                            break
                    elif h < a:
                        lo = max(lo, F(k - b, a - h))
                    else:
                        v = F(b - k, h - a)
                        hi = v if hi is None else min(hi, v)
                else:
                    if hi is None or lo < hi:
                        win.append((lo, hi))
            # Every strict winning interval starts at zero on this panel.
            assert all(lo == 0 and hi is not None for lo, hi in win)
            key = shared, str(max(hi for lo, hi in win)) if win else "never"
            out[key] += 1
            first.setdefault(key, [p, q, A, B])
    return [[k, out[k], first[k]] for k in sorted(out)]


def run(times, inputs):
    return census(times, inputs, compare)
