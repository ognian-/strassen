"""Minimum reliable probes of one compiler schedule, with a choice on the other."""

from itertools import combinations

from ..fortyseven.common import get

REQUIRES = ("response",)


def edges(rows):
    witness = {}
    for i, j in combinations(range(len(rows)), 2):
        a = frozenset(
            k for k, (x, y) in enumerate(zip(rows[i], rows[j], strict=True)) if x != y
        )
        assert a
        witness.setdefault(a, (i, j))
    return [
        (sorted(a), w)
        for a, w in sorted(witness.items(), key=lambda t: sorted(t[0]))
        if not any(z < a for z in witness)
    ]


def prices(C, n):
    # Minimal constraints. Dominated moves are allowed. Select one
    # actual deficient constraint and branch on covering it once.
    from functools import cache

    at = [a for a, _ in C]
    effects = {
        x: tuple(i for i, a in enumerate(at) if x in a)
        for x in set().union(*map(set, at))
    }
    allowed = [
        x
        for x, u in effects.items()
        if not any(set(u) < set(v) for v in effects.values())
    ]

    @cache
    def visit(G):
        if not any(G):
            return 0, []
        k = max(range(len(at)), key=lambda j: (G[j], -len(at[j])))
        values = []
        for x in sorted(allowed):
            if x in at[k]:
                v, w = visit(
                    tuple(max(0, y - (j in effects[x])) for j, y in enumerate(G))
                )
                values.append((1 + v, [x, *w]))
        return min(values)

    return visit((n,) * len(at))


def triangle(D):
    # A square unit triangular submatrix on all nonzero columns.
    def visit(cols):
        if not cols:
            return []
        for i, K in enumerate(D):
            u = [j for j in cols if K[j]]
            if len(u) == 1:
                return [(i, u[0]), *visit([j for j in cols if j != u[0]])]
        raise AssertionError

    return visit([j for j in range(len(D[0])) if any(t[j] for t in D)])


def run(times, inputs):
    results = []
    for j, t in enumerate(get("response", inputs)):
        A = t["benefits"]
        B = list(zip(*A, strict=True))
        F = triangle(A)
        assert len(F) == t["rectangles"]["minimum"]
        probes = []
        for k, D in enumerate((A, B)):
            C = edges(D)
            verify = []
            for h in range(1, 10):
                minimum, words = prices(C, h)
                formula = ((8 * h, 4 * h + h % 2), (4 * h, 3 * h))[j][k]
                assert minimum == formula
                assert all(sum(x in a for x in words) >= h for a, _ in C)
                assert max(words.count(x) for x in words) <= min(
                    t["sides"][1 - k]["counts"]
                )
                verify.append((h, minimum, words))
            probes.append({"obligations": C, "prices": verify})
        results.append({"triangle": F, "probes": probes})
    return results
