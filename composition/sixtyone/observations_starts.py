"""Many strict components with the original First caps and no activation."""

from fractions import Fraction as Q

from ..sixty.observations_faces import (
    changes,
    intervals,
    masks,
    schedules,
    starts,
    trips,
)
from .observations import emit


def geometry():
    g = trips((1, 2), "first", 2, 1)
    cost = lambda q: changes(q, (2, 3, 3))
    return {
        str(q): [
            [r, t, z, cost(r), cost(z), starts(q, r), starts(q, z)]
            for r, t, z in triples
        ]
        for q, triples in g.items()
    }


def quote(m):
    n = 4 * m * m
    k = 8 * n
    f = 2 * n * n + 1
    D = Q(13, 4) + 2 * f + k - 4 * n
    p0 = Q(2 * n * n, n + m - 1) - 2 + Q(1, 10)
    return n, k, f, D, p0


def value(k, p, f, R=3, w=1):
    """Integer-scaled direct Bellman table on all completions."""
    target = (2, 3, R)
    g = trips((1, 2) if R == 3 else (0, 1), "first", 2, 1)
    un = p.denominator
    b = p.numerator

    def pay(q, U):
        return (1 + 2 * bool(U & 4) + 3 * bool(U & 8) + f * changes(q, target)) * un

    base = {(q, U): pay(q, U) for q in g for U in (masks(q), 28)}
    edges = {}
    for q, U in base:
        edges[q, U] = [
            (
                pay(r, U | masks(r)) + b * starts(q, r) + w * un * changes(q, r),
                b * (starts(q, t) + starts(t, z))
                + w * un * (changes(q, t) + changes(t, z)),
                (z, U | masks(z) | masks(t)),
            )
            for r, t, z in g[q]
        ]
    v = base
    for _ in range(k):
        v = {
            s: max(base[s], min(max(a, h + v[t]) for a, h, t in E))
            for s, E in edges.items()
        }
    return Q(min(v[q, masks(q)] + b * (4 in q) for q in g), un)


def ladder(m):
    n, k, f, D, p0 = quote(m)
    chart = []
    for j in range(n, n + m):
        valley = Q(2 * n * n, j) - 2
        for offset in (0, 1):
            p = valley + offset
            v = value(k, p, f)
            contracts = [(k + 1) * p, D + 2 * p, D - p0 + 3 * p]
            fees = [5 + f + min(contracts[:u]) for u in (2, 3)]
            gaps = [F - v for F in fees]
            assert all((u > 0) == (offset == 0) for u in gaps), (m, j, p, gaps)
            assert all(u != 0 for u in gaps), (m, j, p, gaps)
            chart.append(
                [j, str(p), str(v), *map(str, gaps), contracts.index(min(contracts))]
            )
    return {
        "m": m,
        "n": n,
        "k": k,
        "f": f,
        "D": str(D),
        "kink": str(p0),
        "chart": chart,
    }


def run():
    old = []
    for req, k, f, w, D in [
        (3, 5, Q(97, 32), Q(1, 32), Q(363, 64)),
        (2, 9, Q(24), Q(3), Q(59)),
    ]:
        G = trips((1, 2) if req == 3 else (0, 1), "first", 2, 1)
        for q in G:
            for r, t, z in G[q]:
                assert starts(q, z) == starts(q, t) + starts(t, z)
                if starts(q, z) == 2:
                    assert 4 not in q and all(
                        not starts(z, c) and starts(z, a) <= 1 for a, h, c in G[z]
                    )
                if 4 in q:
                    assert not starts(q, z)
        rows = schedules(req, "first", k)[0][-1]
        edges = intervals(rows, f, w, [(k + 1, 0), (2, D)])
        assert len(edges) == 2 and Q(edges[0][1]) < Q(edges[1][0])
        old.append([req, k, edges])
    return {
        "geometry": geometry(),
        "gap": old,
        "ladder": [ladder(m) for m in (2, 4, 8)],
    }


if __name__ == "__main__":
    emit(run)
