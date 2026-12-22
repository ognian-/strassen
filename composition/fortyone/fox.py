"""Add one insurance instrument and apply an independently chosen separator."""

from ..forty.fox import covers, old
from ..forty.clocks import witness, split, f
from ..thirtynine.common import get as control
from .common import get
from itertools import combinations
from functools import cache
from fractions import Fraction as F
from math import lcm


def direction():
    i, j, k, _, _, score, s, t = min(get("clocks"), key=lambda r: F(r[5]))
    ws = [witness(), split(0, 1), split(1, 3)]

    def vec(x, y):
        return [
            sum(x[u] * y[v] for u, v in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in f.x.f.MONOMIALS
        ]

    g = next(q for key, sign, q in control("clocks")["banks"] if key == i)
    _, _, _, a, b = next(t for r, d, t in g if (r, d) == (2 * j, 2 * j + 1))
    u, y, w, z, _ = ws[j]
    v, _, h, *_ = ws[k]
    x, q = F(s), F(t)
    L = [(1 - x) * a0 + x * F(sum(u), sum(v)) * a1 for a0, a1 in zip(u, v)]
    R = [(1 - q) * a0 + q * F(sum(w), sum(h)) * a1 for a0, a1 in zip(w, h)]
    out = [a * left - b * r for left, r in zip(vec(L, y), vec(R, z))]
    D = lcm(*(x.denominator for x in out))
    return [i, j, k, score, s, t], [int(x * D) for x in out]


def run(times, inputs):
    H, cuts, banks = covers()
    primary = set.intersection(*map(set, cuts))
    base = tuple(get("fox")["certification"]["purchase"])
    tag, v = direction()
    rays = [old.witness()[-1], old.split(0, 1)[-1], old.split(1, 3)[-1], v]

    def make(w):
        def read(B):
            return sorted(abs(old.f.x.x.dot(row, w)) for row in B)

        added = [read(old.extra([t])) for t in H]
        return [
            (
                read(old.f.bank() + old.extra(sorted(S)))[-5:],
                [[] if t in S else x for t, x in zip(H, added)],
            )
            for S in banks
        ]

    tables = list(map(make, rays))

    @cache
    def worst(chosen, j):
        best = None
        for i, (scores, added) in enumerate(tables[j]):
            z = sorted(scores + sum((added[k] for k in chosen), []))
            r = F(z[-5], z[-1]), i
            if best is None or r < best:
                best = r
        return best

    def quote(h, indices):
        # Dropping extra instruments can improve a ratio by removing
        # its denominator. Include zero and one failure as well as two.
        out = []
        for loss in [0, 1, 2]:
            r, i, j, g = min(
                (*worst(g, j), j, g)
                for j in indices
                for g in combinations(h, len(h) - loss)
            )
            out.append([str(r), i, j, g])
        return out

    records = []
    for i in [None, *sorted(set(range(len(H))) - primary - set(base))]:
        h = tuple(sorted(base + (i,))) if i is not None else base
        records.append([i, quote(h, range(3)), quote(h, [3])])
    # All positive distinct-plane six-purchases meeting the same three cuts.
    rows = []
    for h in combinations(
        [i for i, t in enumerate(H) if i not in primary and t[2] > 0], 6
    ):
        if len({H[i][:2] for i in h}) < 6 or any(
            len(set(h) & set(c)) < 3 for c in cuts
        ):
            continue
        rows.append([h, quote(h, [3])])
    return dict(vertex=tag, base=base, insured=records, positive=rows)
