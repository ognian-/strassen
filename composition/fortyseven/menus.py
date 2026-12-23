"""Simultaneous routing, placement in two domains and one context bit."""

from collections import Counter
from itertools import combinations, product

from ..fortyfive.menus import control, union
from ..fortysix.menus import sites


def motion(j, split, jobs, core, domain):
    # Directly enumerate one sender per request. Stock is the number of
    # distinct installed (relative table, sender) pairs.
    opts = []
    for v, z in jobs:
        masks, index, *_ = domain(v)
        w = dict(z)
        assert set(w) == {m ^ v for m in masks}
        packet = sum(w[m ^ v] << index[m] for m in masks)
        assert all((packet >> index[m] & 4095) == w[m ^ v] for m in masks)
        opts.append([x for x in core if (x ^ v).bit_count() <= 1])
    ids = {z: i for i, (_, z) in enumerate(jobs)}
    best = {}
    for xs in product(*opts):
        n = len({(ids[z], x) for x, (_, z) in zip(xs, jobs)})
        loads = Counter(tuple(sorted((v, x))) for x, (v, z) in zip(xs, jobs) if v != x)
        row = [max(loads.values(), default=0), loads.total(), xs]
        if n not in best or row < best[n]:
            best[n] = row
    return [j, split, len(jobs), sorted(best.items())]


def run(times, inputs):
    # Two domains with site fees 0,1 and 2,3. Sale of a slot includes
    # the original copy. A provider restriction can force a different pair.
    placements = []
    for assignment in [(0, 0, 1, 1), (0, 1, 0, 1)]:
        picks = min(
            [sum(q), q]
            for h in range(1, 5)
            for q in combinations(range(4), h)
            if all(any(assignment[i] != f for i in q) for f in [0, 1])
        )
        placements.append(
            [assignment, picks, Counter(s[0] + picks[0] for *_, (_, *s) in sites())]
        )
    rows = []
    for q, c, cap, _, cases in control("codes"):
        for _, n, (words, logs) in cases:
            for i, j, d, f, p in logs:
                rule = dict(p[2])
                if len(set(rule.values())) == 1:
                    continue
                # One installed context is a threshold on the erased symbol.
                good = [
                    k
                    for k in range(q - 1)
                    if all(
                        len({v for x, v in rule.items() if (int(x) <= k) == b}) <= 1
                        for b in (False, True)
                    )
                ]
                rows.append([q, c, n, i, j, sorted(rule.items()), good])
    return dict(motion=union(times, inputs, motion), sites=placements, context=rows)
