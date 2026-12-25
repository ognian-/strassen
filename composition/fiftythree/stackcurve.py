"""Hit accounting, work thresholds and every compact reservation size."""

import json
from collections import Counter

from ._frames import old_queries
from ._recency import action, curve, distances, gains, profile


def trained():
    P = [tuple(sorted(S)) for d, _, S in old_queries() if d < 3]
    R = {}
    for m in (4096, 16384, 32768):
        n = m // 144
        scores = Counter()
        for k in P:
            if k in scores or len(scores) < n:
                scores[k] += 1
            else:
                scores.subtract(tuple(scores))
                scores = +scores
        R[m] = len(scores)
    return R


def run(times, inputs):
    z = json.loads((inputs / "metasearch.json").read_text())
    rows = {
        (l, b, k, m): dict(zip(z["fields"], counts, strict=True))
        for l, m, b, k, counts, ns in z["runs"]
    }
    results = []
    D = trained()
    for lane in range(4):
        data = distances(lane)
        C = curve(data, (32768 - 128) // 14)
        info = []
        for cap in (4096, 16384, 32768):
            for size in (32, 5):
                n = (cap - 128) // (size + 9)
                q = n - 3 * n // 4
                a, b, H = gains(data, n, q)
                counts = []
                best = sum(max(u, v) for _, u, v, *_ in H)
                for mode in range(2, 10):
                    row = rows[lane, cap, size, mode]
                    if mode == 2:
                        assert a == row["hits"]
                    if mode == 3:
                        assert b == row["hits"]
                    if mode == 4:
                        ordinary = row["capacity"] - row["quota"]
                        assert int((data[0] <= ordinary).sum()) == row["hits"]
                        assert row["entries"] == D[cap] and a >= row["hits"]
                    if mode >= 5:
                        v = action(H, mode, q)
                        assert v[:5] == [
                            row[k]
                            for k in ["hits", "hotHits", "changes", "arms", "credit"]
                        ]
                        assert best == v[0] + v[6]
                        counts.append(v)
                assert a == C["at"][n][0] and b - a == C["at"][n][1]
                info.append(
                    [cap, size, n, q, a, b, best, counts, H if lane in (1, 2) else []]
                )
        results.append({"lane": lane, "curves": C, "tables": info})
    profile.cache_clear()
    return results
