"""Length signals before a pooled inspection of staggered candidate rows."""

from collections import Counter
from functools import cache
from itertools import permutations
from math import factorial

from .common import past


def one(g, r, t):
    # All held rows have the same direct bill t. Deleting a candidate
    # never removes the original fallback.
    start = r
    setup = len(g) * (len(g) - 1).bit_length()
    if r <= setup:
        return r, t
    r -= setup
    for z in sorted(g, key=lambda x: (x[0].bit_count(), x[1].bit_length())):
        if r < z[3]:
            return 0, start + t
        r -= z[3]
        if z[2] is not None:
            return r, start - r + min(t, t * z[2])
    return r, start - r + t


def price(pools, n, t, P):
    import numpy as np

    sig = {}
    effects = []

    def signature(g):
        v = tuple(one(g, r, t) for r in range(n * t + 1))
        if v not in sig:
            sig[v] = len(sig)
            effects.append(v)
        return sig[v]

    # One row in each full pool loses its second candidate. Repeat all
    # cyclic positions at equal frequency without revealing the phase.
    groups = Counter()
    for pool in pools:
        for i in range(n):
            groups[
                i,
                tuple(
                    signature(row[:1] if j == i else row) for j, row in enumerate(pool)
                ),
            ] += 1
    W = np.asarray(effects, dtype=np.int16)

    def cost(g):
        r = np.full(len(P), n * t, dtype=np.int16)
        bill = np.zeros_like(r)
        for j in P.T:
            r, z = W[np.take(g, j), r].T
            bill += z
        return bill

    by = np.zeros((n, len(P)), dtype=np.int32)
    oracle = 0
    lift = 0
    for (i, g), v in groups.items():
        b = cost(g)
        by[i] += v * b
        oracle += v * int(b.min())
        lift += v * int(b[0])
    allcost = by.sum(axis=0)
    idx = int(allcost.argmin())
    fixed = int(allcost[idx])
    M = len(pools) * n
    binary = []
    for j in range(n):
        U = by[j]
        V = allcost - U
        l, r = int(U.argmin()), int(V.argmin())
        binary.append([int(U[l] + V[r]), j, P[l].tolist(), P[r].tolist()])
    best = min(binary)
    adaptive = int(by.min(axis=1).sum())
    # No extra sorting step if the selected permutation is stored. Charge
    # one description per permutation using the full factorial alphabet.
    storage = (factorial(n) - 1).bit_length()
    full = M * (n - 1).bit_length()
    sorted_late = 0
    swaps = 0
    # A stable partition that moves the short row to the end. Count each
    # adjacent swap. A direct scan reads every length if no pivot is sent.
    for i in range(n):
        r = sum(factorial(k) for k in range(1, n - i))
        assert P[r].tolist() == [j for j in range(n) if i != j] + [i]
        sorted_late += int(by[i, r])
        swaps += (n - i - 1) * len(pools)
    assert 0 < oracle <= adaptive <= best[0] <= fixed <= lift
    key = min(
        [
            fixed + storage,
            best[0] + M + 2 * storage + (n - 1).bit_length(),
            adaptive + full + n * storage,
            sorted_late + swaps + full,
        ]
    )
    # The encoder knows the pivot, the decoder initially does not.
    # An internal node describes a genuine bipartition at installation.
    # At runtime the sender pays one bit on every visit.
    _, indexes = np.unique(by, axis=1, return_index=True)
    V = by[:, indexes]

    @cache
    def plan(M):
        k = M.bit_count()
        rows = [j for j in range(n) if M >> j & 1]
        A = V[rows].sum(axis=0)
        j = int(indexes[int(A.argmin())])
        best = (int(A.min()) + storage + 1, int(A.min()), storage + 1, 0, P[j].tolist())
        # Keep the least pivot at the left child to remove orientation.
        if k == 1:
            return best
        i = M & (M - 1)
        while i:
            a, b = plan(i), plan(M ^ i)
            msg = k * len(pools) + a[3] + b[3]
            install = k + a[2] + b[2]
            run = a[1] + b[1]
            total = msg + install + run
            if total < best[0]:
                best = (total, run, install, msg, [i, a[-1], b[-1]])
            i = (i - 1) & (M & (M - 1))
        return best

    full_plan = plan((1 << n) - 1)
    return {
        "n": n,
        "tick": t,
        "prefix": full_plan,
        "rows": M,
        "groups": len(groups),
        "signatures": len(sig),
        "identity": lift,
        "common": [fixed, P[idx].tolist()],
        "one": best,
        "by": [adaptive, [P[int(r.argmin())].tolist() for r in by]],
        "oracle": oracle,
        "stable": [sorted_late, swaps],
        "charged": [storage, full, key],
    }


def run(times, inputs):
    import numpy as np

    held = [q for panel in past(41, "packing") for q in panel if q[0] >= 1000]
    assert len(held) == 456 and all(not q[6] and len(q[2]) == 2 for q in held)
    out = []
    for n in (2, 3, 5, 7, 9):
        pools = [
            [q[2] for q in (held + held[:n])[i : i + n]] for i in range(0, len(held), n)
        ]
        P = np.array(list(permutations(range(n))), dtype=np.int16)
        for t in (2, 3, 4, 5):
            out.append(price(pools, n, t, P))
    return out
