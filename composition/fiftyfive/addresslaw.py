"""Two paid predecessor classes and ordered address trees on the original layouts."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import accumulate
from random import Random

import numpy as np

from ..fiftyfour.blockfees import alphabetic, desc, legs
from ..fiftyfour.common import past
from ..fiftyfour.pascaldata import unpack
from ..fiftyfour.passages import traces

SHIFT = (-2, -1, 0, 1, 1, 2, 7)


def matrix(H):
    k = len(H)
    n = sum(H)
    S = np.array(list(accumulate(H, initial=0)))
    x = np.arange(n)
    t = np.searchsorted(S[1:], x, side="right")
    C = sum(
        np.bincount(t * k + np.roll(t, -j), minlength=k * k).reshape(k, k)
        for j in SHIFT
    )
    return S, C


def fit(M):
    k = M.shape[1]
    t = len(M)
    P = np.zeros((t, k + 1), M.dtype)
    P[:, 1:] = M.cumsum(axis=1)
    V = np.zeros((t, k + 1, k + 1), M.dtype)
    for s in range(2, k + 1):
        for i in range(k + 1 - s):
            j = i + s
            V[:, i, j] = (
                P[:, j]
                - P[:, i]
                + (V[:, i, i + 1 : j] + V[:, i + 1 : j, j]).min(axis=1)
            )
    return V[:, 0, -1]


def bill(S, T, first, second, cut, addr, prev):
    fixed = next_tree = old = flips = selection = 0
    A = B = 0
    for i in addr:
        r = bisect_right(S, i) - 1
        here = legs(S, T, i)
        fixed += here
        if prev is None:
            old += here
            next_tree += legs(S, first, i)
        else:
            j = bisect_right(S, prev) - 1
            flips += (j ^ r).bit_count()
            selection += 1
            old += int(j != 0) + int(j + 1 < len(S) - 1 and i >= S[j])
            if j != r:
                old += here
            next_tree += legs(S, first if j < cut else second, i)
            A += int(j < cut)
            B += int(r == j)
        prev = i
    return [fixed, next_tree, selection, old, flips, A, B]


def fresh(seed, j, n, p):
    rng = Random(seed + 1000 * j)
    x = rng.randrange(n)
    out = []
    for _ in range(4096):
        mix = rng.randrange(32)
        y = rng.randrange(n)
        step = rng.choice(SHIFT)
        out.append((out[-1] if out else x) + step if mix < 7 * p else y)
        out[-1] %= n
    return x, out


def lifetime(charge, delta):
    return None if delta <= 0 else int(charge // delta) + 1


def critical(H, C, fixed, records, d, extra, c=Q(1, 16)):
    """Maximal selection fee against both competitors and first strict win."""
    n = sum(H)
    g = Q(records[-1]["gain"])
    b0, b1 = (Q(r["previous"]) for r in records[::4])
    assert b0 < 0 < g < b1
    # Compare one and two trees with the previous-block control. Each
    # competitor is affine, so only endpoints and their crossing matter.
    A = np.outer(H, H).astype(object)
    B = n * C.astype(object)

    def edge(inv):
        flip = d * inv
        alpha = min(Q(1), (flip - b0) / (b1 - b0))
        v, w = alpha.numerator, alpha.denominator
        if v == w:
            return g - extra * inv, alpha
        z = (8 * w - 7 * v) * A + v * B
        M = z.cumsum(axis=0)[:-1]
        V = fit(M) + fit(z.sum(axis=0) - M)
        top = Q(8 * w * n * fixed - int(V.min()), 8 * w * n * n)
        return top - extra * inv, alpha

    top, x = edge(Q(0))
    assert 0 < top < g
    out = [str(top), str(x), str(c)]
    if c >= top:
        return out
    # For every policy its gap against each alternative increases with H,
    # after normalizing by H. Seek the first horizon with strict advantage.
    lo, hi = 0, lifetime(extra, top - c)
    while hi > lo + 1:
        mid = (lo + hi) // 2
        if edge(Q(1, mid))[0] > c:
            hi = mid
        else:
            lo = mid
    low, _ = edge(Q(1, hi - 1))
    high, y = edge(Q(1, hi))
    assert low <= c < high
    return [*out, hi, str(y), str(low), str(high)]


def price(j, H, orders):
    k = len(H)
    n = sum(H)
    S, C = matrix(H)
    S = S.tolist()
    fixed, T = alphabetic(H)
    assert S[-1] == n and int(C.sum()) == 7 * n
    tree = 2 * k - 1
    d = (k - 1).bit_length()
    extra = tree + 2 * d
    V = desc(H, orders)
    records = []
    for q in range(5):
        den = 32 * n * n
        A = (32 - 7 * q) * np.outer(H, H) + q * n * C
        assert np.all(A.sum(axis=0) == 32 * n * np.array(H))
        M = A.cumsum(axis=0)[:-1]
        B = A.sum(axis=0) - M
        Z = fit(M) + fit(B)
        cut = int(Z.argmin()) + 1
        a, one = alphabetic(M[cut - 1].tolist())
        b, two = alphabetic(B[cut - 1].tolist())
        assert a + b == int(Z.min())
        g = Q(32 * n * fixed - a - b, den)
        flips = old = 0
        for l, row in enumerate(A.tolist()):
            for i, z in enumerate(row):
                flips += z * (i ^ l).bit_count()
                old += z * (
                    int(l != 0)
                    + int(l + 1 < k and i >= l)
                    + int(i != l) * legs(S, T, S[i])
                )
        flips = Q(flips, den)
        previous = Q(fixed, n) - Q(old, den)
        # Strict wins when installation plus per-call comparison and write charges
        # are below the one-tree expense. Retain the previous ID and both trees.
        prices = [
            [lifetime(extra + r * d, g - c - r * flips) for c in (0, Q(1, 2), 1)]
            for r in (0, Q(1, 32), 1)
        ]
        comp = [lifetime((1 + r) * d, previous - r * flips) for r in (0, Q(1, 32), 1)]
        control = (
            [bill(S, T, one, two, cut, addr, None) for addr in orders] if q == 4 else []
        )
        for z, b0 in zip(control, V[-1], strict=False):
            assert [z[i] for i in (0, 3, 6, 4)] == [b0[i] for i in (0, 1, 3, 4)]
        fitted = []
        for seed in (55311, 55312):
            start, addr = fresh(seed, j, n, q)
            fitted.append(bill(S, T, one, two, cut, addr, start))

        def code(t):
            return "0" if len(t) == 1 else "1" + code(t[1]) + code(t[2])

        records.append(
            {
                "quarter": q,
                "cut": cut,
                "trees": [code(one), code(two)],
                "gain": str(g),
                "flips": str(flips),
                "previous": str(previous),
                "first": prices,
                "probe_first": comp,
                "control": control,
                "fresh": fitted,
            }
        )
    assert Q(records[0]["gain"]) == 0 and Q(records[-1]["gain"]) < 1
    return {
        "size": [n, k],
        "first_tree": code(T),
        "stateless": fixed,
        "extra": extra,
        "competition": critical(H, C, fixed, records, d, extra),
        "free_context": V[2],
        "rows": records,
    }


def run(times, inputs):
    S = unpack(past(54, "pascaldata"))
    old = past(54, "twosizes")
    data = []
    for j, ((n, m, X), pricefile) in enumerate(zip(S, old, strict=True)):
        H = [z[0] for z in pricefile[-1][-1]]
        orders = traces(n, m, j, X)
        data.append(price(j, H, orders[4:6]))
    return {"saving": sum(t[-2][2] - t[-1][2] for t in old), "files": data}
