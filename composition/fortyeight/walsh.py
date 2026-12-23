"""Price vertical and horizontal travel independently with common output hubs."""

from collections import Counter
from itertools import combinations_with_replacement, permutations, product

from ..fortyfive.prices import run as census


def compare(pairs, triples, factors):
    out = Counter()
    first = {}
    for p, q in product(permutations(range(4)), repeat=2):

        def best(g, *, p=p, q=q):
            log = {}
            for ts, E in g:
                fee = sum(abs(d) * (1 + abs(p.index(i) - q.index(j))) for i, j, d in E)
                for u, v in combinations_with_replacement(range(4), 2):
                    cost = fee
                    for t in ts:
                        x, y = factors[t]
                        L = [p.index(i) for i in p if x[i]] + [
                            q.index(j) for j in q if y[j]
                        ]
                        cost += min(sum(abs(a - h) for a in L) for h in (u, v))
                    log[u, v] = min(log.get((u, v), 10**9), cost)
            return log

        A, B = best(pairs), best(triples)
        independent = min(A.values()) + min(B.values())
        shared, u, v = min((A[h] + B[h], *h) for h in A)
        key = (independent, shared, min(A[h, h] + B[h, h] for h in range(4)))
        out[key] += 1
        first.setdefault(key, [p, q, u, v])
    return [[k, out[k], first[k]] for k in sorted(out)]


def run(times, inputs):
    return census(times, inputs, compare)
