"""Time-stamped carries on the three reduced eighteen-word witnesses."""

import json
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

import numpy as np

from ..fiftyfour.wirefive import bank
from ..fiftyfour.wireminimal import rank

REQUIRES = ("eighteenpins",)


def panel(x, w):
    X, A = bank((2, 2, 2, 3, 3, 3))
    T = w["words"]
    b = w["offset"]
    z = np.array(w["weights"])
    steps = np.array(
        [[a[j] for a, j in zip(w["coeff"], word, strict=True)] for word in X[T]]
    )
    h = steps.sum(1)
    assert not ((h - b) % 7).any()
    assert ((h - b) // 7 @ z) % 7 == 1
    assert rank(A[:, T]) == 17 and not (A[:, T] @ z % 7).any()
    # The closing step is fixed, at (7-b)/7, for every path.
    complete = (h + 7 - b) // 7
    signs = (steps > 0).sum(1) + 1
    reversal = ((-steps) % 7).sum(1) + b
    assert np.array_equal(reversal, 7 * (signs - complete))
    assert reversal // 7 @ z % 7 == 6
    profile = {}
    for k in range(7):
        for S in combinations(range(6), k):
            u = steps[:, S].sum(1)
            g = [int(((u + d) // 7 @ z) % 7) for d in range(7)]
            profile[S] = g
            assert g[0] != 0 or rank(np.vstack([A[:, T], u // 7])) == 17
            if k <= 2:
                assert not any(g)
            if k >= 4:
                assert set(g) == {1}
    return {
        "hit": x,
        "rows": steps.tolist(),
        "triple": [[S, v] for S, v in profile.items() if len(S) == 3],
        "winding": complete.tolist(),
        "profile": profile,
    }


def run(times, inputs):
    w = json.loads((Path(inputs) / "eighteenpins.json").read_text())["classification"][
        "hits"
    ]
    Q = [panel(i, v) for i, v in enumerate(w)]
    rows = [h.pop("profile") for h in Q]
    routes = []
    for d in range(7):
        bins = Counter()
        options = []
        for p in permutations(range(6)):
            S = tuple(sorted(p[:3]))
            v = tuple(r[S][d] for r in rows)
            bins[v] += 1
            if all(v):
                options.append((sum(x > y for x, y in combinations(p, 2)), p, v))
        routes.append(
            {
                "start": d,
                "values": sorted(bins.items()),
                "best": min(options, default=None),
            }
        )
    return {"classes": Q, "routes": routes}
