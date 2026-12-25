"""Lifts of each labelled equality forest. Quotient out renaming only after counting."""

from collections import Counter, defaultdict
from itertools import permutations, product
from math import comb

from .sevennames import partitions, price, reduced, trees


def classify(p):
    n = 7
    E = [(i, j) for j in range(p, n) for i in range(j)]
    ind = {e: 1 << j for j, e in enumerate(E)}
    actual = price(n, p, lifts=True)
    by = defaultdict(Counter)
    sample = {}
    for S, T in sorted(actual):
        h = (S | T).bit_count()
        by[S][h] += 1
        sample.setdefault((S, h), T)

    def decode(mask):
        return [e for i, e in enumerate(E) if mask >> i & 1]

    def code(L):
        return sum(ind[tuple(sorted(e))] for e in L)

    # Derive the number of placements for any prescribed forest by
    # inclusion-exclusion on unserved leaves, independent of price().
    left = set()
    for P in partitions(n, p):
        H = reduced(len(P), p)
        data = []
        for Q in H:
            deg = [0] * len(P)
            for x, y in Q:
                deg[x] += 1
                deg[y] += 1
            base = [(i, j) for j in range(p) for i in range(j)]
            V = Q + base
            paths = [(*range(p), *w) for w in product(range(3), repeat=len(P) - p)]
            assert not any(all(t[i] != t[j] for i, j in V) for t in paths)
            optional = [
                any(
                    all(t[i] != t[j] for i, j in Q)
                    for t in (
                        a[:z] + (b,) + a[z + 1 :] for a in paths for b in range(3)
                    )
                )
                for z in range(p)
            ]
            data.append((len(Q), deg, optional))
        for T in product(*(trees(A) for A in P)):
            F = [e for G in T for e in G]
            S = code(F)
            assert S not in left
            left.add(S)
            leaf = Counter(v for e in F for v in e)
            leaves = [sum(leaf[v] == 1 for v in A) for A in P]
            estimate = Counter()
            for h, deg, optional in data:
                m = 1
                for i, A in enumerate(P):
                    q = leaves[i] - int(i < p and optional[i] and leaf[i] == 1)
                    m *= sum(
                        (-1) ** x * comb(q, x) * (len(A) - x) ** deg[i]
                        for x in range(q + 1)
                    )
                if m:
                    estimate[h + len(F)] += m
            assert estimate == by[S], (p, P, F, estimate, by[S])
    result = []
    hist = Counter()
    maxima = {
        e: max([h for x, L in by.items() if x.bit_count() == e for h in L])
        for e in range(4)
    }
    while left:
        k = min(left)
        edges = decode(k)
        orbit = set()
        for x, y in product(permutations(range(p)), permutations(range(p, n))):
            a = (*x, *y)
            orbit.add(code((a[i], a[j]) for i, j in edges))
        assert orbit <= left and all(by[t] == by[k] for t in orbit)
        left -= orbit
        z = max(by[k], default=0)
        e = k.bit_count()
        result.append(
            [e, edges, len(orbit), sorted(by[k].items()), decode(sample.get((k, z), 0))]
        )
        hist[e, z, maxima[e]] += len(orbit)
    return [p, sorted(hist.items()), sorted(result)]


def run(times, inputs):
    return [classify(p) for p in (2, 3)]
