"""One physical question list shared across representative families."""

from itertools import combinations

from ..fortythree.pins import reconstruct
from .common import get


def common(panels):
    trees = [[set(t[1]) for t in p["trees"]] for p in panels]
    pairs = [u ^ v for g in trees for u, v in combinations(g, 2)]
    keys = sorted(set.union(*pairs))
    D = {0: []}
    for x in keys:
        b = sum(1 << j for j, t in enumerate(pairs) if x in t)
        for m, r in list(D.items()):
            if (m | b) not in D or len(D[m | b]) > len(r) + 1:
                D[m | b] = r + [x]
    return D[(1 << len(pairs)) - 1], len(D)


def run(times, inputs):
    z = get("pins")
    panels = list(z.values())
    new = [reconstruct(k, True) for k in z]
    win = common(panels)
    # Replace an owner family by a decomposition into clades from one actual tree.
    owners = [set(t[1]) for p in new for t in p["trees"]]
    cells = lambda q, p: len({tuple(x in H for x in q) for _, H, _ in p["trees"]})
    varying = set.union(*(set(t["slots"]) for t in panels))
    return dict(
        original=win,
        other=common(new),
        both=common(panels + new),
        transfer=[cells(win[0], p) for p in new],
        trees=[p["trees"] for p in new],
        owner=[[sorted(g & varying), [cells(g, p) for p in panels]] for g in owners],
    )
