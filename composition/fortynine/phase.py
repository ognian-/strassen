"""All switch fees from zero to 256 on the second loss."""

from fractions import Fraction as F
from itertools import pairwise, product

from ..fortyeight.phase import classify, get
from ..fortythree.phase import forget


def run(times, inputs):
    _, S, loss, _ = get("optics")["phase"][0]
    L = [
        [
            loss[(k + int(j >= 3)) % len(loss)][j % 3][(j // 3) ^ int(j % 3 == 0)]
            for j in range(6)
        ]
        for k in range(len(loss))
    ]

    def cost(f):
        return forget(L, 256 * S, f * S, False, (0, 1, 2), 0, S, True)[0][0]

    base = cost(0)
    cuts = {F(0), F(256)}
    for rows in product([x for r in L for x in r], repeat=3):
        for h in range(4):
            c = sum(rows) + S * (1 + 256 * h) - base
            for k in (-1, 1, 2):
                v = F(-c, k * S)
                if 0 < v < 256:
                    cuts.add(v)
    # First test all open cells and endpoints. Equality of feasible sets
    # follows between crossings, including tied endpoint-only policies.
    cuts.update((a + b) / 2 for a, b in pairwise(sorted(cuts)))
    out = []
    for f in sorted(cuts):
        v = base + S * f
        assert cost(f) == v
        h = classify(f, v, 0)
        out.append([str(f), h["count"], [t[0] for t in h["parts"]]])
    return out
