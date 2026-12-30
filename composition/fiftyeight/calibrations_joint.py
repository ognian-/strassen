"""Two joint physical pivot moves, then an arbitrary single erasure."""

from collections import Counter

import numpy as np
from gmpy2 import gcd, gcdext, mpz

from ..fiftyfive import _oddminor as om
from ..fortyseven.common import past
from ..lv_pilot import diagonals as dl


def receiver(p):
    # Directly aggregate each signed chord population. No dense ambient cube.
    starts = dl.representatives(p)
    masks = sorted(starts)
    x, y = np.array([dl.shells.point(starts[k]) for k in masks]).T
    positions = []
    total = 0
    for v in [x + y, x - y] + ([x + 2 * y] if p == 8 else []):
        u, b = np.unique(v, return_inverse=True)
        positions.append(dict(zip(masks, b + total, strict=True)))
        total += len(u)
    words = dl.planar.trees(p)
    U = np.zeros((total, len(words)), dtype=np.int64)
    for j, w in enumerate(words):
        mates = dl.planar.matching(dl.planar.dyck(w))
        values = dl.cycles.products(tuple((i, k) for i, k in enumerate(mates) if i < k))
        for loc in positions:
            np.add.at(U[:, j], [loc[i] for i in values], list(values.values()))
    chosen = om.binary(U)[0]
    assert len(chosen) == len(words)
    return U, chosen


def charges(G, H, d, z, i):
    # K spans relations which also vanish on the lost position.
    C = [(G[z] * b - H[z] * a) // d for a, b in zip(G, H, strict=True)]
    a, u, v = gcdext(G[i], H[i])
    b, x, y = gcdext(a, C[i])
    if b != 1:
        return None
    V = [x * (u * r + v * s) + y * c for r, s, c in zip(G, H, C, strict=True)]
    K = [(G[i] * s - H[i] * r) // d for r, s in zip(G, H, strict=True)]
    assert V[i] == 1 and K[i] == 0 and gcd(*K) == 1
    return V, K


def reduce_bill(V, K):
    j = max(range(len(K)), key=lambda t: abs(K[t]))
    n = -V[j] // K[j]
    R = [a + n * b for a, b in zip(V, K, strict=True)]

    def objective(t):
        values = [abs(r + t * k) for r, k in zip(R, K, strict=True)]
        return max(values), sum(values)

    # Discrete convexity. Find one point on each optimum plateau and
    # certify the lex optimum via its two neighbours.
    candidates = []
    for q in (0, 1):
        peak, total = objective(q)
        candidates.append((peak, total, q))
    c, l, k = min(candidates)
    for sign in (-1, 1):
        if (c, l) > objective(k + sign):
            lo, hi = 0, 1
            while objective(k + sign * hi) > objective(k + sign * (hi + 1)):
                lo, hi = hi, hi * 2
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if objective(k + sign * mid) > objective(k + sign * (mid + 1)):
                    lo = mid
                else:
                    hi = mid
            k += sign * hi
            c, l = objective(k)
            break
    assert (c, l) <= min(objective(k - 1), objective(k + 1))
    value = [(r + k * b) for r, b in zip(R, K, strict=True)]
    return [int(c), int(l), j, int(sum(z != 0 for z in value)), value]


def investigate(p):
    U, installed = receiver(p)
    A = U[installed]
    n = len(A)
    meta = past(57, "binthree")[str(p)]["anchors"]
    extras = meta["entrants"]
    z, j = meta["drop"]
    assert installed[z] == j and not set(installed) & set(extras)
    old = past(56, "binpairs")[str(p)]["physical"]
    d = mpz(old["determinant"])
    X = []
    previous = past(56, "readback")[str(p)]["population"]
    peak0, target = previous["minimum"][:2]
    queries = np.vstack(
        [
            U[extras],
            np.eye(n, dtype=np.int64)
            if p == 6
            else np.eye(1, n, target, dtype=np.int64),
        ]
    )
    for m, t in om.lifted(A, queries, int(d)):
        assert d % m == 0
        X.append([mpz(k) * (d // m) for k in t])
    G, H = X[0] + [-d, mpz(0)], X[1] + [mpz(0), -d]
    assert abs(G[z]) == old["coprime_min"][1] and gcd(d, G[z]) == 1
    C = [(G[z] * b - H[z] * a) // d for a, b in zip(G, H, strict=True)]
    assert all(G[z] * b - H[z] * a == d * c for a, b, c in zip(G, H, C, strict=True))
    index = [int(gcd(a, b, c)) for a, b, c in zip(G, H, C, strict=True)]
    physical = installed + extras
    # The price is for recovering a retired physical value, arbitrary
    # over all signed populations. Other physical rows retain cost one.
    take = sorted(
        {
            n,
            n + 1,
            z,
            next(i for i in range(n) if index[i] == 1),
            min((i for i in range(n) if index[i] > 1), default=z),
        }
    )
    # Canonical population targets include the true previous worst row.
    R = []
    for T in X[2:]:
        r = (T[z] * gcdext(G[z], d)[1]) % d
        Y = [a - r * b for a, b in zip(T + [0, 0], G, strict=True)]
        assert all(y % d == 0 for y in Y)
        R.append([y // d for y in Y])
    rows = []
    for i in take:
        fees = charges(G, H, d, z, i)
        if fees is None:
            rows.append([i, physical[i], index[i]])
            continue
        W, K = fees
        peak, l, slot, support, V = reduce_bill(
            [int(b == i) - a for b, a in enumerate(W)], K
        )
        assert V[i] == 0
        for t in sorted({0, n // 2, n - 1}):
            assert (
                sum(a * int(b) for a, b in zip(V, U[physical, t], strict=True))
                == U[physical[i], t]
            )
        charges1 = []
        for r in R:
            m, u, _, _, value = reduce_bill(
                [a - r[i] * b for a, b in zip(r, W, strict=True)], K
            )
            assert value[i] == 0
            charges1.append((m, u))
        price = charges1[target if p == 6 else 0]
        if i == n + 1:
            assert price[0] == peak0
        rows.append(
            [
                i,
                physical[i],
                index[i],
                peak,
                l,
                slot,
                support,
                int(V[slot]),
                *price,
                max(r for r, b in charges1),
                sum(b for r, b in charges1),
            ]
        )
    stats = Counter(index)
    return {
        "size": n,
        "target": target,
        "old": peak0,
        "extras": extras,
        "pivot": z,
        "counts": sorted(stats.items()),
        "indices": index,
        "odd": sum(i % 2 for i in index),
        "charged": rows,
        "two": [int(G[z]), int(H[z]), int(C[n + 1])],
    }


def run(times, inputs):
    return [investigate(p) for p in (6, 7, 8)]
