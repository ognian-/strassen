"""Endpoint test, outer contexts and a control where the two signs coexist."""

from collections import Counter

import numpy as np
from scipy.sparse.csgraph import shortest_path

from ..fortyseven.common import get
from ._licenses import FIRST, N, classes, panel, update


def order(D, p, q, u, v):
    h = int(D[q, u])
    if D[p, u] == D[q, v] == h + 2 and D[p, v] >= h + 3:
        return h, int(D[p, v] - h)


def chain(R, entry):
    D = R.D
    hist = Counter()
    new = 0
    exceptional = []
    dual = []
    for a, b in zip(*np.where(D[:, :N] == 2), strict=True):
        edge = (int(a), int(b))
        if edge == FIRST:
            continue
        tests = []
        for (p, q), (u, v) in ((FIRST, edge), (edge, FIRST)):
            res = order(D, p, q, u, v)
            if res:
                tests.append((p, q, u, v, *res))
        if not tests:
            continue
        assert len(tests) == 1
        p, q, u, v, h, k = tests[0]
        Z = classes(R, edge)
        synergy = Z == 5
        assert Z[p, v] == (5 if k == 3 else 4)
        unique = np.count_nonzero(synergy)
        # Exact rectangle of possible strict joint improvements.
        strict = (
            (D[:, [u]] == D[:, [p]] + h + 2)
            & (D[q] == D[v] + h + 2)
            & (D >= D[:, [p]] + D[v] + h + 3)
        )
        assert np.array_equal(strict, Z >= 4)
        assert not np.any(synergy[:, -1])
        if unique:
            new += 1
            assert not np.any(Z == 3)
            extra = D[:, [p]] + D[v]
            length = int(extra[synergy].min())
            hist[h, k, length] += 1
            if length > 1:
                assert not synergy[p].any() and not synergy[:, v].any()
                witness = tuple(map(int, np.argwhere(synergy & (extra == length))[0]))
                exceptional.append([edge, int(unique), witness, int(D[witness])])
        else:
            assert k == 4
            dual.append(
                [edge, int(np.count_nonzero(Z == 3)), int(np.count_nonzero(Z == 4))]
            )
    assert new == len(entry["complement"])
    assert new + len(dual) == sum(
        t["two"] if R.mode == 0 else t["extra"] for _, t in entry["by_orders"]
    )
    return {"series": sorted(hist.items()), "both_sides": exceptional, "mixed": dual}


def control():
    # A two-edge gap between each of 0,1 and 2,3. Opposite signs on
    # a single simple graph with both licenses offered throughout.
    G = np.zeros((11, 11), dtype=np.int16)
    edges = [
        (0, 6),
        (6, 1),
        (1, 2),
        (2, 7),
        (7, 3),
        (0, 4),
        (4, 8),
        (8, 2),
        (1, 9),
        (9, 5),
        (5, 3),
        (6, 10),
        (10, 7),
    ]
    for a, b in edges:
        G[a, b] = G[b, a] = 1
    D = shortest_path(G, directed=True).astype(np.int16)
    assert D[0, 1] == D[2, 3] == 2
    T = []
    for flags in range(4):
        A = G.copy()
        d = D.copy()
        for i, pair in enumerate(((0, 1), (2, 3))):
            if flags >> i & 1:
                A[pair] = 1
                d = update(d, pair)
        assert np.array_equal(shortest_path(A, directed=True), d)
        T.append([int(d[0, 3]), int(d[4, 5])])
    assert T == [[4, 5], [4, 4], [4, 4], [3, 4]]
    return [edges, T]


def run(times, inputs):
    S = get("secondreturns", inputs)
    return {
        "physical": [chain(panel(i), entry) for i, entry in enumerate(S)],
        "control": control(),
    }
