"""All optimal start pairs, grouped by the legal compiler exchanges."""

import json

from ._circles import classify, parity
from ._classes import classes, paired, reachable
from ._cut import counts, layers, preprocess, source, table
from ._strata import components, marked, start, strata


def tags(F, G, p, X, Y, mode):
    C = components(F, p, mode)
    D = components(G, p, mode)
    H = marked(F, G, C, D)
    M = strata(F, C)
    N = strata(G, D)
    return [
        len(M),
        len(N),
        len(H),
        H.get((start(X, C), start(Y, D)), 0),
        sum(M[i] * N[j] for i, j in H),
        sum(H.values()),
    ]


def geometry(G):
    d, r, M = parity(G)
    return [d, r, len(classify(G, M))]


def panel(x):
    j, cap, S, P, base = x
    data = [preprocess(table(S, l)) for l in (0, 1)]
    results = []
    for i, (p, z) in enumerate(zip(P[1:], base["cases"][1:], strict=True)):
        a, A = layers(data[0], p)
        b, B = layers(data[1], p)
        X, Y = z["paths"]
        assert [a, b] == z["bills"]
        sig = [tags(A, B, p, X, Y, w) for w in range(3)]
        assert all(m[-1] == z["nested"] for m in sig)
        assert bool(sig[-1][3]) == (z.get("width") == 1)
        C = classes(A, (j, cap, i) in [(1874, 12, 8), (7, 12, 0)])
        D = classes(B, (j, cap, i) == (1874, 12, 5))
        H = paired(A, B, C, D) if z["nested"] else []
        assert sum(u for s, t, u in H) == z["nested"]
        M, N = C[0], D[0]
        assert sum(M["sizes"]) == counts(A) and sum(N["sizes"]) == counts(B)
        starts = reachable(M, N, H)
        assert starts[0] <= sig[-1][4] and starts[-1] == (
            counts(A) * counts(B) if H else 0
        )
        results.append(
            {
                "sides": [M, N],
                "paired": H,
                "reachable": starts,
                "tags": sig,
                "occupancy": [geometry(A), geometry(B)],
            }
        )
    return {"program": j, "capacity": cap, "cases": results}


def run(times, inputs):
    from multiprocessing import Pool

    prev = json.loads((inputs / "compiler.json").read_text())
    with Pool(4) as pool:
        return pool.map(panel, [(*t, b) for t, b in zip(source(), prev, strict=True)])
