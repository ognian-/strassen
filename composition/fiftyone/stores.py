"""Reprice a fourth store after the first capacity cut."""

from itertools import combinations

from ..fortyseven.common import get
from ..fortythree.search import placements


def separate(masks, quota):
    for k in range(1, len(masks) + 1):
        for ids in combinations(range(len(masks)), k):
            m = 0
            for i in ids:
                m |= masks[i]
            demand = sum(quota[i] for i in ids)
            if m.bit_count() < demand:
                return [ids, demand, m.bit_count()]


def audit(tag, groups, quotes):
    if tag != "unit":
        return None
    _, radius, _, logs = get("search")[0]
    n, c, edit, *_ = next(t for t in logs if not any(t[-1]))
    key = next(
        K
        for (N, (C, K)), e in groups.items()
        if N == n and c == C and list(map(list, e)) == edit
    )
    rows = list(zip(*(quotes(m) for m, w in key for _ in range(w))))
    U, V = [
        [sum(1 << j for j, x in enumerate(r) if x <= lim) for r in rows]
        for lim in (radius, radius - 1)
    ]
    q, r = divmod(n, 3)
    assert r == 2
    triple = next(
        ids
        for ids in combinations(range(132), 3)
        if not separate([U[i] for i in ids], [q + 1, q + 1, q])
    )
    a, b, d = triple
    cut = separate([V[a], V[b], U[d]], [q + 1, q + 1, q])
    assert cut
    q, r = divmod(n, 4)
    from collections import Counter

    labels = range(4)
    T = sorted(
        [ids for k in range(1, 5) for ids in combinations(labels, k)],
        key=lambda p: -len(p),
    )
    out = []
    for keep in (2, 3):
        for penalty in (0, 1, 2):
            V = [
                sum(1 << j for j, x in enumerate(row) if x <= radius - penalty)
                for row in rows
            ]
            C = Counter()
            for left in combinations(triple, keep):
                for right in combinations(
                    sorted(set(range(132)) - set(triple)), 4 - keep
                ):
                    D = left + right
                    for extra in combinations(labels, r):
                        M = [(V if i in extra else U)[t] for i, t in enumerate(D)]
                        fail = 0
                        for j, ids in enumerate(T):
                            m = 0
                            for i in ids:
                                m |= M[i]
                            if m.bit_count() < q * len(ids) + sum(
                                i in extra for i in ids
                            ):
                                fail |= 1 << j
                        C[fail] += 1
            best = None
            if not C[0]:
                best = next(
                    [T[i] for i in L]
                    for k in range(1, 16)
                    for L in combinations(range(15), k)
                    if all(sum(1 << j for j in L) & v for v in C)
                )
            out.append([keep, penalty, C.total(), C[0], best])
    return out


def run(times, inputs):
    return placements(audit)[0]
