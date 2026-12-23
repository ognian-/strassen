"""Exact necessary proportionalities on the two parity types of rank three."""

from itertools import combinations, product
from functools import cache
from collections import Counter


def partitions(ids):
    if not ids:
        yield ()
        return
    for length in (2, 3):
        for other in combinations(ids[1:], length - 1):
            t = (ids[0], *other)
            for p in partitions(tuple(i for i in ids if i not in t)):
                yield (t,) + p


def run(times, inputs):
    from sympy import symbols, groebner, factor_list, expand

    a, b, c, d = symbols("a b c d")
    variables = [a, b, c, d]
    results = []
    for weight in [3, 4]:
        slots = []
        for x, y, z, w in product([1, -1], repeat=4):
            if x * y * z * (w if weight == 4 else 1) == 1:
                slots.append((1 + a * x + b * y, 1 + c * z + d * w))

        @cache
        def classify(eqs):
            # A common nonzero target normalizes the offsets. Exclude
            # diagonal coincidences of shifted points if a pair needs them distinct.
            G = groebner(eqs, *variables, order="lex", domain="QQ")
            if G.contains(a**0):
                return ()
            polynomials = tuple(p.as_expr() for p in G.polys)
            for h in variables:
                if G.contains(h):
                    return ()
            for x, y in slots:
                if G.contains(x) and G.contains(y):
                    return ()
            for f in polynomials:
                factors = factor_list(f)[1]
                if len(f.free_symbols) == 1 and all(
                    g.as_poly().total_degree() > 1 for g, n in factors
                ):
                    return ()
                if len(factors) > 1 or factors[0][1] > 1:
                    return tuple(
                        sorted(
                            set.union(
                                *(set(classify((*polynomials, g))) for g, n in factors)
                            ),
                            key=str,
                        )
                    )
            return (polynomials,)

        hist = Counter()
        left = []
        for P in partitions(tuple(range(8))):
            equations = []
            for g in P:
                x, y = slots[g[0]]
                for i in g[1:]:
                    u, v = slots[i]
                    equations.append(expand(x * v - y * u))
            terms = classify(tuple(equations))

            def distinct(eqs):
                G = groebner(eqs, *variables, order="lex", domain="QQ")
                return all(
                    not all(G.contains(u - v) for u, v in zip(slots[i], slots[j]))
                    for g in P
                    for i, j in combinations(g, 2)
                )

            terms = [t for t in terms if distinct(t)]
            hist[len(P), bool(terms)] += 1
            if terms:
                left.append([P, [[str(v) for v in row] for row in terms]])
        results.append([weight, sorted(hist.items()), left])
    return results
