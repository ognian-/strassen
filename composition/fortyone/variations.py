"""Eliminate ten-row banks using direction cuts and learned failed punctures."""

from ..thirtythree.variations import old, systems_for_exchange, insert, reduce_row
from .common import get
from itertools import combinations
from functools import cache
from math import lcm, gcd


def run(times, inputs):
    pool, systems, *_ = systems_for_exchange(times)
    data = old("variations")
    R = []
    for sys in systems:
        t = {}
        for i in data["prefix"]:
            assert insert(t, sys[i])
        A = {i: reduce_row(t, sys[i]) for i in data["live"]}
        K = sorted(set().union(*A.values()))

        def row(v):
            m = lcm(*(x.denominator for x in v.values()))
            q = [int(m * v.get(j, 0)) for j in K]
            d = gcd(*q)
            return [x // d for x in q]

        R.append({i: row(v) for i, v in A.items()})
    cost = {i: sum(max(1, x.bit_length()) for x in pool[i][1]) for i in R[0]}
    ids = sorted(
        (i for i in cost if cost[i] + sum(sorted(cost.values())[:9]) <= 33783),
        key=lambda i: (cost[i], i),
    )
    assert len(ids) <= 64

    def support(T, a, b, z, w):
        return sum(1 << j for j, i in enumerate(ids) if z * T[i][a] + w * T[i][b])

    cuts = [support(R[0], j, j, 1, 0) for j in range(8)]
    extra = set()
    for T in R:
        for i, j in combinations(range(8), 2):
            for t in ids:
                u, v = T[t][i], T[t][j]
                if u or v:
                    extra.add(support(T, i, j, v, -u))
    cuts += sorted(extra - set(cuts), key=lambda q: (q.bit_count(), q))
    assert all(cuts)

    @cache
    def valid(t):
        for T in R:
            piv = {}
            for i in t:
                row = T[i]
                while any(row):
                    a = next(j for j, x in enumerate(row) if x)
                    if a not in piv:
                        piv[a] = row
                        break
                    b = piv[a]
                    row = [u * b[a] - v * row[a] for u, v in zip(row, b)]
                    if any(row):
                        h = gcd(*row)
                        row = [x // h for x in row]
            if len(piv) != len(t):
                return False
        return True

    def witness(t):
        return next(
            (
                s
                for s in combinations(t, 2)
                if not valid(tuple(sorted(set(t) - set(s))))
            ),
            None,
        )

    # Bound a feasible ten-row price by complementing each direction cut.
    # Maximize on the actual finite bank using an integer program.
    import highspy as hi

    h = hi.Highs()
    h.silent()
    h.setOptionValue("threads", 1)
    h.setOptionValue("mip_rel_gap", 0.0)
    X = [h.addBinary() for i in ids]
    h.addConstr(sum(X) == 10)
    for cut in cuts:
        h.addConstr(sum(x for j, x in enumerate(X) if cut >> j & 1) >= 3)
    h.maximize(sum(cost[i] * x for i, x in zip(ids, X)))
    ceiling = round(h.getObjectiveValue())
    bound = h.getInfo().mip_dual_bound
    assert h.getModelStatus() == hi.HighsModelStatus.kOptimal and bound < ceiling + 1
    chosen = sorted(i for i, x in zip(ids, X) if h.val(x) > 0.5)
    assert sum(cost[i] for i in chosen) == ceiling
    from collections import Counter

    # Stack the two coordinate systems, keeping the primitive normalization fixed.
    def dependent(rows):
        piv = {}
        for v in rows:
            v = list(v)
            while any(v):
                j = next(k for k, a in enumerate(v) if a)
                if j not in piv:
                    piv[j] = v
                    break
                u = piv[j]
                v = [x * u[j] - y * v[j] for x, y in zip(v, u)]
                d = gcd(*v)
                if d:
                    v = [x // d for x in v]
            else:
                return True
        return False

    previous = get("variations")["dependencies"][0]
    learned = [set(t) for t, z in previous]
    counts = Counter()
    common = []
    for n in range(2, 6):
        for t in combinations(ids, n):
            if any(set(g) <= set(t) for g in common):
                continue
            if not any(g <= set(t) for g in learned) and n == 5:
                # The full test is still performed. No cut is inferred.
                counts["unseeded"] += 1
            if dependent([R[0][i] + R[1][i] for i in t]):
                common.append(t)
            counts[str(n)] += 1
    return dict(
        ids=ids,
        cost=[cost[i] for i in ids],
        cuts=cuts,
        ceiling=ceiling,
        chosen=chosen,
        failed=witness(chosen),
        tested=counts,
        common=common,
    )
