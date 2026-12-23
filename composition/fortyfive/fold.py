"""One incoming change per order, checked by replaying the suffix."""

from collections import Counter
from itertools import combinations, product

from ..forty.fold import BITS, ORDERS, intersections, simulate
from .common import get, past


def run(times, inputs, repair=None):
    z = past(41, "fold")
    H = z["table"]
    L, R = z["initial"]
    V = z["changed"]
    cells = past(24, "dispatch")["cells"]
    sig = get("menus")["fold"][1]
    feasible = []
    counts = Counter()
    for a, b in combinations(range(len(V)), 2):
        edits = sum(x != y for x, y in zip(sig[a], sig[b]))
        counts["edits" + str(edits)] += 1
        if not all(intersections([V[a], V[b]], cells)):
            continue
        counts["compatible"] += 1
        for choice in product([a, b], repeat=2):
            tables = [v[:] for v in H]
            initial = [L[:], R[:]]
            for k, x in enumerate(V):
                if k == b:
                    continue
                w = H[0][:]
                for j, o in enumerate(ORDERS):
                    w[BITS.index(o[0])] = sig[k if k != a else choice[j]][j]
                for t in initial:
                    t[x] = len(tables)
                    if k == a:
                        t[V[b]] = len(tables)
                tables.append(w)
            assert initial[0] == initial[1]
            bad, _ = simulate(tables, initial, None)
            counts[str(len(bad))] += 1
            if repair and len(bad) == 2:
                feasible.append(repair(a, b, choice, tables, initial, bad))
            if not bad:
                feasible.append([a, b, choice, len(tables)])
    return dict(counts=dict(counts), feasible=feasible)
