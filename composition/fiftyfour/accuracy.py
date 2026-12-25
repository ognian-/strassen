"""Price a supplementary reading under a simultaneous bounded perturbation."""

from fractions import Fraction as Q
from functools import cache

import numpy as np

from . import _addresses as ad


def approach(p, order, mask, frozen=False):
    """Minimum adjacent interchanges to reach this half (allow complements)."""
    full = (1 << (2 * p)) - 1
    best = None
    for target in [mask, mask ^ full]:
        active = [j for j, v in enumerate(order) if target >> v & 1]
        for j in range(p + 1):
            if frozen and p - j != sum(i < p for i in active):
                continue
            t = sum(abs(u - j - i) for i, u in enumerate(active))
            w = (t, j, target)
            if best is None or w < best:
                best = w
    t, j, target = best
    X = [x for x in order if target >> x & 1]
    Y = [x for x in order if not (target >> x & 1)]
    T = Y[:j] + X + Y[j:]
    L = order.copy()
    moves = []
    for k, u in enumerate(T):
        for i in range(L.index(u) - 1, k - 1, -1):
            L[i], L[i + 1] = L[i + 1], L[i]
            moves.append(format(i, "x"))
    assert L == T and len(moves) == t
    assert target in {sum(1 << x for x in T[i : i + p]) for i in range(p + 1)}
    assert not frozen or format(p - 1, "x") not in moves
    return t, "".join(moves)


@cache
def ratios(h):
    # Enumerate slopes by exact value. The later count is an integer
    # histogram, with multiplicity equal to the absolute coefficient.
    W = np.full((2 * h + 1, 2 * h + 1), -1, dtype=np.int32)
    vals = {}
    for i in range(-h, h + 1):
        for j in range(-h, h + 1):
            if j:
                vals.setdefault(Q(i, j), []).append((i, j))
    q = sorted(vals)
    for k, u in enumerate(q):
        for i, j in vals[u]:
            W[i, j] = k
    return W, q, q.index(0)


def price(R, addresses, b, height):
    # All rows indexed by normalized addresses. Within an address, b and
    # -b give the same possible error factors.
    v = R[b]
    tab, slopes, zero = ratios(height)
    repeat = np.concatenate([np.repeat(np.arange(len(v)), np.abs(v)), [len(v)]])

    def median(a):
        tags = np.append(tab[a, v], zero).astype(np.int32)
        s = tags[repeat]
        j = (len(s) - 1) // 2
        k = int(np.partition(s, j)[j])
        return slopes[k]

    exact = Q(-1)
    integral = -1
    hits = []
    for key, cap in addresses:
        if cap <= exact:
            break
        row = R[key]
        q = median(row)
        u, t = q.numerator, q.denominator
        e = Q(int(np.abs(row * t - u * v).sum()) + abs(u), t)
        r, n = min(
            (int(np.abs(row - r0 * v).sum()) + abs(r0), r0)
            for r0 in {u // t, -((-u) // t)}
        )
        assert 0 < e <= r <= cap
        if e > exact:
            exact = e
            re = (key, str(q))
        if r > integral:
            integral = r
            ri = (key, n)
        hits.append(key)
    return (exact, re), (Q(integral), ri), len(hits)


def study(p, kind):
    last, keys = ad.route(p, ad.menu(p, kind))
    R, _ = ad.inverse(p, keys)
    m = ad.panel(p)[2]
    allkeys = list(map(int, m[: len(m) // 2]))
    heights = abs(R).sum(axis=1)
    ranking = sorted(
        ((i, int(heights[i])) for i in allkeys), key=lambda q: (-q[1], q[0])
    )
    result = {}
    tested = 0
    height = int(abs(R).max())
    for mask in allkeys:
        a, b, count = price(R, ranking, mask, height)
        tested += count
        cost, route = approach(p, last[-1], mask, kind == "frozen")
        for label, (err, (worst, k)) in zip(("rational", "integral"), (a, b)):
            key = (cost, label)
            entry = (err, mask, worst, k, route)
            if key not in result or result[key] > entry:
                result[key] = entry
    curves = {}
    for label in ("rational", "integral"):
        line = []
        best = None
        for distance, c in sorted(result):
            if c != label:
                continue
            val, mask, worst, k, route = result[distance, c]
            if best is not None and val >= best:
                continue
            best = val
            end = ad.permute(last[-1], route)
            ad.physical(p, [end])
            full = (1 << (2 * p)) - 1
            assert set(ad.observe(end)) & {mask, mask ^ full}
            line.append([distance, str(val), mask, worst, k, route])
        assert line[0][:2] == [0, str(ranking[0][1])]
        curves[label] = line
    return {"pairs": p, "basis": kind, "rows": len(allkeys), "scored": tested, **curves}


def run(times, inputs):
    return [
        study(p, k)
        for p in range(3, 8)
        for k in (["open", "frozen"] if p < 7 else ["open"])
    ]
