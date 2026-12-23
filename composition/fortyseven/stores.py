"""Reprice a fourth store after the first capacity cut."""

from itertools import combinations

from ..fortythree.search import placements
from .common import get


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
    import highspy as hi

    best = None
    trials = feasible = 0
    for x in range(132):
        if x in triple:
            continue
        stores = [*triple, x]
        for extra in combinations(range(4), r):
            trials += 1
            Q = [q + (i in extra) for i in range(4)]
            M = [(V if i in extra else U)[t] for i, t in enumerate(stores)]
            if separate(M, Q):
                continue
            feasible += 1
            h = hi.Highs()
            h.silent()
            h.setOptionValue("threads", 1)
            y = {
                (i, j): h.addVariable(lb=0, ub=1)
                for i in range(4)
                for j in range(n)
                if M[i] >> j & 1
            }
            for i in range(4):
                h.addConstr(sum(v for (k, j), v in y.items() if k == i) == Q[i])
            for j in range(n):
                h.addConstr(sum(v for (i, k), v in y.items() if k == j) == 1)
            h.minimize(sum(rows[stores[i]][j] * v for (i, j), v in y.items()))
            assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
            ass = [
                next(i for i in range(4) if (i, j) in y and h.val(y[i, j]) > 0.999)
                for j in range(n)
            ]
            cost = sum(rows[stores[i]][j] for j, i in enumerate(ass))
            assert abs(cost - h.getObjectiveValue()) < 1e-6
            cand = [cost, stores, Q, ass]
            if not best or cand < best:
                best = cand
    # Repeat the Hall calculation one unit higher, retaining the triple.
    lifted = []
    A = [sum(1 << j for j, x in enumerate(r) if x <= radius + 1) for r in rows]
    for x in range(132):
        if x in triple:
            continue
        for extra in combinations(range(4), r):
            Q = [q + (i in extra) for i in range(4)]
            M = [(U if i in extra else A)[t] for i, t in enumerate([*triple, x])]
            if not separate(M, Q):
                lifted.append([x, extra])
    return [triple, cut, trials, feasible, best, len(lifted), lifted[:1]]


def run(times, inputs):
    return placements(audit)[0]
