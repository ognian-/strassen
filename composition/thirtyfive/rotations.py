"""A named, paid tag on an undemanded spare parent at slot zero."""

from ..thirtythree.rotations import test, keys, r
from .common import get


def run(times, inputs):
    panel = get("rotations")["pairs"]
    assert len(panel) == 480 and all(t[-1][-1][0] == 0 for t in panel)
    out = []
    for j, f in enumerate(r.get("rotations", r.XXVI)):
        for i, w in enumerate(f["witnesses"]):
            sets, menu = zip(*(keys(p) for p in w))
            for v in sorted(set.union(*sets) - sets[0]):
                if not any(h[1] == v for g in menu for h in g):
                    continue
                cc = [q | {v} for q in sets]
                tags = sorted({h for g in menu for h in g if h[2] == v}, key=str)
                old = sum(len(s - sets[k - 1]) for k, s in enumerate(sets))
                new = sum(len(s - cc[k - 1]) for k, s in enumerate(cc))
                states = []
                for h in [None, *tags]:
                    seed = {} if h is None else {v: h}
                    cost, log, after = test(menu, cc, (0, 1, 2, 3), None, seed)
                    states.append([h, after.get(v) == h, cost, after.get(v), log])
                out.append([j, i, v, max(map(len, cc)), old, new, states])
    return out
