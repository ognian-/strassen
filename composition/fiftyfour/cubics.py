"""Every first-port assignment on the cube and on K(3,3). Full tensor witnesses."""

from collections import Counter
from itertools import product

from ..fiftytwo._torus import graph
from ..fortyseven.common import get
from ._cubics import Table, adj, normalize, realize


def cube(n):
    return normalize([(i, j) for i, j, _ in graph(n)[1]])


def global_order(L, R):
    # Can all locally designated first incidences come first in one edge list?
    need = {(i, j) for i, S in enumerate(L) for j in S}
    E = []
    while need:
        row = sorted(
            (i, j)
            for i, j in need
            if ((i, L[i][0]) not in need or L[i][0] == j)
            and ((R[j][0], j) not in need or R[j][0] == i)
        )
        if not row:
            return None
        E.extend(row)
        need.difference_update(row)
    return E


def census(edges):
    L, R = adj(edges)
    n = len(L)
    totals = Counter()
    examples = {}
    for Q in product(range(3), repeat=2 * n):
        G = [U[q:] + U[:q] for U, q in zip(L + R, Q)]
        a, b = G[:n], G[n:]
        E = global_order(a, b)
        A, B, _ = Table(a, b).optimum()
        key = int(bool(E)), A[0], B[0]
        if E and key not in examples:
            test = Table(*adj(E)).optimum()
            assert [test[i][0] for i in [0, 1]] == [A[0], B[0]]
            examples[key] = E
        totals[key] += 1
    return sorted(totals.items()), [examples[k] for k in sorted(examples)]


def instance(E, orders):
    A, B, tests = Table(*adj(E)).optimum()
    return {
        "edges": E,
        "bound": A,
        "exact": B,
        "counts": tests,
        "schedule": realize(E, B[0], B[2], orders),
    }


def run(times, inputs):
    # The first gap on the small random draws that motivated the full census.
    gap = [
        (0, 3),
        (3, 3),
        (0, 1),
        (2, 3),
        (1, 0),
        (3, 1),
        (1, 2),
        (3, 2),
        (1, 1),
        (0, 0),
        (2, 2),
        (2, 0),
    ]
    R = get("rightgaps", inputs)["orders"]
    B = get("vertexwidth", inputs)
    scores = {tuple(a): q for a, f, q, r in B["events"]}
    for p, t in [(0, 1), (1, 2)]:
        assert all(max(a - 2, b) >= 18 for a, b in scores[0, 3, p, t])
    assert [v[0] for v in get("rightgaps", inputs)["orders"]] == [
        16,
        17,
        18,
        18,
        18,
        18,
        17,
        16,
    ]
    Z = {}
    for name, G in [("complete", list(product(range(3), repeat=2))), ("cube", cube(1))]:
        counts, examples = census(G)
        Z[name] = [counts, [instance(e, R) for e in examples]]
    Z["gap"] = instance(gap, R)
    Z["torus"] = [instance(cube(i), R) for i in [1, 2]]
    return Z
