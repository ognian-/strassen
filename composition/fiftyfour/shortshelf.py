"""Delete an actual catalogue fragment for one complete acquisition label."""

from collections import defaultdict
from itertools import permutations

from ..fortyseven.common import get
from ._equal import Library, relations, scan


def run(times, inputs):
    S = get("shelves", inputs)
    lib = Library(S)
    records = []
    for t in (0, 3):
        W = S[t][0]
        words = sorted(set(permutations(W)))
        cache = {}
        for i in sorted(set(W)):
            for u in lib.pool:
                V = [(w, relations(w), lib.evaluate(w, (i, u))) for w in words]
                coeff = tuple(tuple(r) for w, k, r in V)
                if coeff not in cache:
                    G = defaultdict(list)
                    for w, k, q in V:
                        G[k].append(q)
                    hidden = []
                    for d in (0, 1):
                        families = [
                            [set(q[d][1]) for q in group] for group in G.values()
                        ]
                        hidden.append(
                            [
                                sum(any(t != g[0] for t in g) for g in families),
                                sum(not bool(set.intersection(*g)) for g in families),
                                sum(
                                    len({q[d][0] for q in group}) > 1
                                    for group in G.values()
                                ),
                            ]
                        )
                    cache[coeff] = len(records)
                    records.append(
                        [t, i, u, hidden, scan(V, False), [r for w, k, r in V]]
                    )
                else:
                    records.append([t, i, u, cache[coeff]])
    return records
