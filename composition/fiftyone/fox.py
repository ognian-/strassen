"""Finite exact upper bounds by ranking the magnitudes, followed by a continuous certificate."""

from fractions import Fraction as F
from itertools import combinations

import numpy as np

from ..fortysix._cover import certify
from ..fortysix.fox import ins, vertex


def run(times, inputs):
    from .common import past

    z = past(49, "fox")
    pool = np.array([x for x in z["remaining"] if 4 not in x])
    H, _, banks = ins.covers()
    masks = np.array(list(combinations(range(7), 5)))
    bounds = [F(1)] * len(pool)
    log = []

    def add(pt, i):
        w = ins.direction(*map(F, pt))

        def read(row):
            return abs(ins.old.f.x.x.dot(row, w))

        S = banks[i]
        G = sorted(map(read, ins.old.f.bank() + ins.old.extra(sorted(S))))[-5:]
        extra = [read(ins.old.extra([j])[0]) if j not in S else F(0) for j in H]
        values = sorted(set(G + extra))
        ids = {v: j for j, v in enumerate(values)}
        T = np.empty((len(pool), 21, 10), np.uint8)
        T[:, :, :5] = [ids[v] for v in G]
        T[:, :, 5:] = np.asarray([ids[v] for v in extra])[pool[:, masks]]
        T.sort(axis=2)
        ratios = sorted({v / u for u in values if u for v in values})
        rank = {v: j for j, v in enumerate(ratios)}
        grid = np.array([[rank[v / u] if u else -1 for u in values] for v in values])
        scores = grid[T[:, :, 5], T[:, :, 9]].min(axis=1)
        assert scores.min() >= 0
        for j, k in enumerate(scores):
            bounds[j] = min(bounds[j], ratios[k])
        cap = max(bounds)
        log.append([list(map(str, pt)), i, str(cap), bounds.count(cap)])
        return cap

    for pt in z["points"][:10]:
        cap = add(pt, 0)
    for pt, i, *_ in past(49, "envelope")["log"][10:]:
        cap = add(pt, i)
    certs = []
    for _ in range(90):
        j = bounds.index(cap)
        selected = pool[j].tolist()
        proof = certify(selected, cap)
        certs.append(proof)
        if not proof[3]:
            break
        _, x, y, *_ = vertex(proof[1], proof[2])
        cap = add((x, y), proof[1])
        if bounds[j] >= F(log[-2][2]):
            (a, b, c), _ = proof[3]
            cap = add((F(b, a), F(c, a)), proof[1])
        assert bounds[j] < F(log[-2][2]) or cap == F(log[-2][2])
    return {
        "log": log,
        "threshold": past(48, "fox")["price"],
        "choice": selected,
        "proofs": certs,
        "closed": not proof[3],
        "bound": str(cap),
        "base": z["checks"][0][0],
    }
