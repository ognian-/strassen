"""A label-independent endpoint test fitted without one graph."""

from collections import Counter
from functools import cache
from itertools import product

import numpy as np

from ..fiftysix.sidebanks import group, hom
from ..fortyseven.common import past


def table(A, sign):
    G = {}
    for j, key in enumerate(A.T):
        G.setdefault(group(key), []).append(j)
    names = list(G)
    paid = [G[g] for g in names]
    good = sum(1 << j for j, y in enumerate(sign) if y)
    full = (1 << len(sign)) - 1

    @cache
    def choose(C, S, remaining, used):
        if hom(C | S, good):
            return -1
        if (
            not remaining
            or (remaining == 1 and C)
            or (remaining < 3 and not hom(C, good))
        ):
            return None
        for j, g in enumerate(names):
            if used[j] >= len(paid[j]):
                continue
            U = used[:j] + (used[j] + 1,) + used[j + 1 :]
            replies = {(C & v, (S & v) | (C & ~v)) for v in (0, *g)}
            if all(
                choose(c, s, remaining - 1, U) is not None
                for c, s in sorted(
                    replies, key=lambda x: (-x[0].bit_count(), -x[1].bit_count(), x)
                )
            ):
                return j
        return None

    d = next(i for i in range(3, 10) if choose(full, 0, i, (0,) * len(G)) is not None)
    lookup = {}
    end = Counter()

    def run(i, C, S, U):
        depth = sum(U)
        j = choose(C, S, d - depth, U)
        if j == -1:
            assert bool(sign[i]) == bool((C | S) & good)
            end[depth, int(not (C >> i & 1))] += 1
            return
        assert j is not None
        pos = paid[j][U[j]]
        assert lookup.setdefault((C, S, U), pos) == pos
        V = U[:j] + (U[j] + 1,) + U[j + 1 :]
        for v in (0, *names[j]):
            if C >> i & 1 or v >> i & 1:
                run(i, C & v, (S & v) | (C & ~v), V)

    for i in range(len(sign)):
        run(i, full, 0, (0,) * len(G))
    ids = sorted(set(lookup.values()))
    steps = []
    for (c, s, u), v in sorted(lookup.items()):
        mask = sum(
            1 << ids.index(k) for j, count in enumerate(u) for k in paid[j][:count]
        )
        steps.append([c, s, mask, ids.index(v)])
    requirements = set()
    for i, p in enumerate(sign):
        for j, q in enumerate(sign):
            if p < q:
                requirements.add(
                    tuple(
                        k
                        for k, g in enumerate(names)
                        if not any((t >> i) & (t >> j) & 1 for t in g)
                    )
                )
    allocations = product(*(range(min(len(L), 3) + 1) for L in paid))
    best, x = min(
        (sum(n), n)
        for n in allocations
        if all(sum(n[k] for k in r) >= 3 for r in requirements)
    )
    fixed = [b for j, v in enumerate(x) for b in paid[j][:v]]
    assert len(fixed) == best
    return d, ids, steps, fixed, [[*k, v] for k, v in sorted(end.items())]


def study(B, cols, t, side, prices):
    # Fit only the quotient of the 27 rows remaining. Equality of the
    # collapsed matrices makes the same deterministic synthesis reusable.
    C = B[:, cols]
    key = [row.tobytes() for row in C.astype(">u2")]

    def compress(keep):
        classes = {}
        for i in keep:
            old = classes.setdefault(key[i], i)
            assert (t[old], side[old]) == (t[i], side[i])
        index = [classes[k] for k in sorted(classes)]
        return C[index], [t[i] for i in index], [side[i] for i in index]

    A, target, labels = compress(list(range(1, 28)))
    certificates = []
    for i in range(28):
        keep = [j for j in range(28) if j != i]
        Z, y, b = compress(keep)
        assert np.array_equal(A, Z) and (target, labels) == (y, b)
        (k,) = np.nonzero((Z == C[i]).all(1))[0]
        assert y[k] == t[i] and b[k] == side[i]
        certificates.append(int(k))
    assert len(A) == 6
    d, ids, steps, fixed, end = table(A, target)
    w = len(ids)
    assert w <= 16
    bits = 17 * w + 6 * (10 * w + 2) + len(steps) * (12 + w + 4)
    survey = 27 * len(cols)
    load = (bits + 23) // 24 + 27 * w
    # One access, one endpoint extraction, six comparisons, lookup.
    per = d * (8 + len(steps).bit_length())
    tariff = []
    for rows, _ in prices:
        for s in zip(*rows, strict=True):
            gain = sum(max(0, x) for x in s) - max(0, sum(s)) - 28 * per
            tariff.append(
                [
                    gain,
                    *[
                        (m * survey + load) // gain + 1 if gain > 0 else None
                        for m in (1, 8)
                    ],
                ]
            )
    return {
        "projection": certificates,
        "support": target,
        "side": labels,
        "addresses": [8 * int(cols[q]) for q in ids],
        "fixed": [8 * int(cols[q]) for q in fixed],
        "rows": A[:, ids].tolist(),
        "program": steps,
        "audit": end,
        "depth": d,
        "cost": [bits, survey, load, per],
        "tariffs": tariff,
    }


def solve(A=None):
    if A is None:
        # Project before generating the eight low-coordinate labels.
        # Their literal ordinal is 8*j+l-1, 0<=j<2058, 1<=l<=8.
        from ..fiftyfive.jetpaths import prefixes

        assert len(past(54, "shearphase")["coordinates"][0]) <= 2058
        K = np.array(
            [
                np.fromiter((i for i, _ in prefixes(case)), dtype=np.uint16)
                for case, _, _ in past(55, "predecessors")
            ]
        )[:, :, None]
        assert K.shape == (28, 18750, 1)
    else:
        K = A // 16464
        assert np.all(K == K[:, :, :1])
    out = []
    for order, bill in zip(
        past(56, "sidebanks")["orders"], past(56, "sidebill")["orders"], strict=True
    ):
        lane, rev, prefix, *_, target, side, _banks = order
        assert bill[:3] == order[:3]
        B = K[:, (np.arange(K.shape[1]) % 5 != 0) == lane, 0]
        if rev:
            B = B[:, ::-1]
        n = B.shape[1]
        slots = np.arange(n // 2, n)
        orig = n - 1 - slots if rev else slots
        rows = [
            study(B, c, target, side, bill[3]) for c in (slots[orig % 5 == 3], slots)
        ]
        out.append([lane, rev, prefix, rows])
    return out
