"""Worst-bit prices for every surviving installation and two answer formats."""

from collections import Counter

from ..fortyseven.common import get
from ._countpeak import cover, menus, optimum, prices


def run(times, inputs):
    S = get("countsets", inputs)["stocks"]
    result = []
    for A in S[:3]:
        k, clip = A["k"], A["clip"]
        counts = Counter()
        L = []
        for X, _, _ in A["cases"]:
            opts = [optimum(X, k, clip, j) for j in range(2)]
            for j, (W, Q, U, w, q) in enumerate(opts):
                assert len({u for i, u, a, t in U}) == len(U)
                counts[X.bit_count(), j, W, w] += 1
            L.append([X, *opts])
        result.append([k, clip, sorted(counts.items()), L])
    return {
        "results": result,
        "work": [x.cache_info().currsize for x in [cover, menus, prices]],
    }
