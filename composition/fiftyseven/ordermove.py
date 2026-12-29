"""Binary and block phase budgets on the two calibrated instruments."""

import itertools
from math import asin, log2, sqrt

from ..fiftyfive._ulamsites import rounded
from ..fortyseven.common import past

A = (0, 1, 2, 4, 7, 13, 24, 44, 84, 161)


def record(k, W, F):
    assert len(W) == k and all(0 < u <= F for u in W)
    sums = [0]
    for v in W:
        sums += [s + v for s in sums]
    order = sorted(range(len(sums)), key=sums.__getitem__)
    assert len(set(sums)) == len(order)
    rank = {x: j for j, x in enumerate(order)}
    B = [max(abs(rank[j] - rank[j ^ (1 << i)]) for j in order) for i in range(k)]
    assert 3 * k * max(B) ** 2 >= 4**k - 1
    v = sorted(sums)
    step = min(b - a for a, b in itertools.pairwise(v))
    ell = k * (8 + 2 * sqrt(2))
    changes = [j for j, z in enumerate(W) if z * (1 << j) != F]
    rad = 2 * sum(abs(asin(z / F) - asin(2.0 ** (-j))) for j, z in enumerate(W))
    bills = []
    for chord in (-1, 0, 1):
        # Minus and plus retune just the last phase. Zero leaves it unturned.
        T = [4 * k * F * chord + 4 * s - 2 * sum(W) for s in v]
        sq = sorted(x * x for x in T)
        delta = min(b - a for a, b in itertools.pairwise(sq))
        rho = (2 ** (4 * step / F) - 1) / (2 ** (4 * step / F) + 1)
        shared = (2 ** (2 * step / F) - 1) / (2 ** (2 * step / F) + 1)
        gain = min(
            (2 ** ((b - a) / F) - 1) * 2 ** (a / F) for a, b in itertools.pairwise(T)
        )
        assert bool(delta) == bool(chord)
        bills.append(
            [
                chord,
                delta,
                rounded(delta / (F * F * ell**2)),
                rounded(gain),
                rounded(4 * step / F),
                rounded(rho),
                rounded(shared),
                rounded(log2(gain)),
            ]
        )
    return {
        "F": F,
        "w": W,
        "moves": changes,
        "angle": rounded(rad),
        "bandwidth": B,
        "step": step,
        "bills": bills,
    }


def three(k):
    assert k >= 4
    F = 7 << (k - 4)
    return record(k, [F >> i for i in range(k - 3)] + [F - 1, F - 2, F - 4], F)


def block(k, m, keep):
    assert 0 < m <= k and m < len(A)
    q = k - m
    f = A[m]
    z = (1 << (m - 1)) // f
    t = z.bit_length() - 1 if keep else 0
    F = 1 << (k - 1 - t) if keep else f << q
    W = [0] * k
    for i in range(q):
        W[k - 1 - t - i] = 1 << i
    free = [j for j, a in enumerate(W) if not a]
    for j, u in enumerate(free):
        W[u] = (f - A[j]) << q
    r = record(k, W, F)
    if keep:
        assert len(r["moves"]) <= m
    z = r["bandwidth"]
    assert all(z[k - 1 - t - i] == 1 << i for i in range(q))
    assert all(z[i] % (1 << q) == 0 for i in free)
    return r


def run(times, inputs):
    panel = past(56, "returnphase")
    result = []
    for k in range(4, 14):
        S = [record(k, [1 << i for i in reversed(range(k))], 1 << (k - 1)), three(k)]
        for m in range(1, min(k, 9) + 1):
            S.extend([block(k, m, False), block(k, m, True)])
        assert S[1]["step"] == 1 and len(S[1]["moves"]) == 3
        assert S[1]["bills"][0][4] > S[0]["bills"][0][4]
        if k <= 9:
            for i, key in ((0, "turned"), (-2, "sum")):
                q = S[i]["bills"][0]
                for a, b in zip(
                    [q[2], q[4], q[3]], panel[str(k)]["same_marks"][key], strict=True
                ):
                    assert abs(a - b) < abs(b) * 1.0e-7
        result.append([k, S])
    return result
