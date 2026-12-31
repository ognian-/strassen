"""A coordinatewise certificate independent of a particular recovery cost."""

import json
from collections import Counter, defaultdict
from fractions import Fraction

from ._binprices import Instrument

REQUIRES = ("binprices",)


def hull(rows, x, y):
    # Minimize X + lambda Y on the positive half-line.
    V = []
    F = []
    for r in sorted(rows, key=lambda a: (a[x], a[y])):
        i, a, b = r[0], r[x], r[y]
        if F and b >= F[-1][2]:
            continue
        F.append((i, a, b))
        while V and Fraction(a - V[-1][1], V[-1][2] - b) <= V[-1][3]:
            V.pop()
        assert V or a == F[0][1]
        z = Fraction(a - V[-1][1], V[-1][2] - b) if V else Fraction(0)
        V.append((i, a, b, z))
    for j, (i, a, b, z) in enumerate(V):
        assert all(r[x] + z * r[y] >= a + z * b for r in rows)
        if j:
            assert V[j - 1][1] + z * V[j - 1][2] == a + z * b
    return {"prices": [i for i, _, _ in F], "starts": [[i, z] for i, a, b, z in V]}


def certify(B, panel):
    G, H, d = B.G, B.H, B.d
    mG, mH = max(map(abs, G)), max(map(abs, H))
    data = []
    for r in panel["prices"]:
        i = r[0]
        u, v = G[i], H[i]
        b, P = (abs(u), mG) if abs(u) >= abs(v) else (abs(v), mH)
        K = [abs((u * t - v * s) // d) for s, t in zip(G, H, strict=True)]
        assert K[i] == 0 and K.count(0) == r[8] + 1
        high = max(K)
        low = min(k for k in K if k)

        def margin(M, E, b=b, high=high, low=low):
            top = (b * M + E) // high
            return int((b - 2 * top) * low // (2 * E))

        pop = margin(r[1], B.h * (b + P))
        physical = margin(r[11], P)
        data.append([i, pop, physical])
    return [
        [
            min(C),
            min(a for a, r in zip(data, C, strict=True) if r == min(C))[0],
            sum(k <= 1 for k in C),
        ]
        for C in ([r[1] for r in data], [r[2] for r in data])
    ]


def study(B, panel):
    rows = panel["prices"]
    groups = defaultdict(set)
    for r in rows:
        groups[r[5]].add(r[4])
    terms = [1, 2, 11, 12]
    assert all(len({r[q] for r in rows}) == len(rows) for q in terms)
    return {
        "n": B.n,
        "bound": certify(B, panel),
        "slot": [[u, len(c)] for u, c in sorted(groups.items())],
        "support": [sorted(Counter(r[k] for r in rows).items()) for k in [3, 13]],
        "hulls": [
            [x, y, hull(rows, x, y)] for x, y in [(1, 2), (11, 12), (1, 11), (2, 12)]
        ],
    }


def run(times=None, inputs=None):
    panels = json.loads((inputs / "binprices.json").read_text())
    return [study(Instrument(p), row) for p, row in enumerate(panels, 6)]
