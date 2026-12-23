"""Cold replay of fresh two-colour edits, with three child selection rules."""

from ..fortyfive.rdic import run as recolour


def run(times, inputs):
    def compare(evaluate, snapshot, trials, base, caches):
        result = summarize(trials, base, snapshot)
        L = result["fresh"]
        picks = []
        for i in [3, 4, 6]:
            row = min(L, key=lambda row: row[i])
            addr, patch = row[:2]
            for cache0 in caches:
                cache0.clear()
            w, b, _ = evaluate({addr: patch})
            assert [w, b] == row[2:4]
            picks.append([i, L.index(row), sum(r[5] if i == 6 else 1 for r in L), w, b])
        result["picks"] = picks
        return result

    return recolour(times, inputs, coupled=True, trial_limit=160, audit_singles=compare)


def summarize(trials, base, snapshot):
    import json

    from .common import old

    earlier = {json.dumps(x[:2]) for x in old("rdic")["singles"]}
    fresh = []
    for addr, patch, dest, w, b, changes in trials:
        if json.dumps([addr, patch]) in earlier:
            continue
        _g, adj, _c = snapshot[addr]
        # Only the source and immediate children are billed as local.
        boundary = [v for v in changes if v[0][0] in dest]
        gap = sum(a - p for _, p, a, _ in boundary)
        fresh.append([addr, patch, w, b, len(adj), len(dest), gap, boundary])
    from collections import Counter
    from fractions import Fraction

    panels = []
    for G in old("curvature")["graphs"]:
        neighbors = {}
        for x, y, k, r, d in G["edges"]:
            for a, b in [(x, y), (y, x)]:
                neighbors.setdefault(a, []).append((b, k, Fraction(r), d))
        wins = Counter()
        for x, N in neighbors.items():
            for j, K in enumerate(
                [
                    lambda row, neighbors=neighbors: len(neighbors[row[0]]),
                    lambda row: -row[1],
                    lambda row: -row[2],
                    lambda row: row[3],
                ]
            ):
                wins[j] += int(max(N, key=lambda row: (K(row), -row[0]))[-1])
        panels.append(
            [len(neighbors), 2 * len(G["edges"]), [wins[i] for i in range(4)]]
        )
    return {"panels": panels, "fresh": fresh}
