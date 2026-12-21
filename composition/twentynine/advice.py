"""A revision of a shared pair after disclosure."""

from collections import Counter
from itertools import product

from ..twentyeight import faces as f
from ..twentyeight import incidence as inc
from .common import old


def faces():
    charts, extensions, limits, _ = f.prepare()
    bank = f.precompute("low", charts, extensions, limits)
    keys, d, rows, gates = f.instance(bank, "global", 14)
    lookup = {k: i for i, k in enumerate(keys)}
    fixed = {i: int(k == 80) for (_, k), i in gates.items()}
    tab = []
    for p in bank[2]:
        if ("p", *p, 1) not in lookup:
            continue
        x, y = [lookup["p", *p, h] for h in (0, 1)]
        values = charts[p][0]
        tab.append((p, x, y, values))
    work = []
    for cap in range(32):
        eq = []
        for p, x, y, V in tab:
            h = cap if p == (108, 161) else 0
            rel = tuple(
                sum(1 << j for j, v in enumerate(V) if (u ^ v).bit_count() <= h)
                for u in V
            )
            eq.append((x, y, -1, 0, rel))
        sol, n = f.csp(d, rows + eq, fixed)
        work.append(n)
        if sol:
            break
        sol0, n0 = f.csp(
            d, rows + [r for r, (p, *_) in zip(eq, tab) if p == (108, 161)], fixed
        )
        assert not sol0
    assert sol
    changes = [[p, V[sol[x]], V[sol[y]]] for p, x, y, V in tab if sol[x] != sol[y]]
    return dict(cap=cap, visits=work, changes=changes, solution=bytes(sol).hex())


def incidence(shared=None):
    table = old("incidence")["incidence"]
    weights = Counter(i for i, flag in table["records"] if flag)
    answers = []
    for code, n in weights.items():
        row = table["catalog"][code]
        label = row["label"]
        policy = row["policy"][-1]
        menus = row["all"]
        target = inc.values(policy["advised"])
        if shared is not None:
            label = shared
        advice = tuple((label >> j) & 1 for j in range(6))
        pairs = [a | b for a, b, c in inc.ORDERS]
        pay = []
        for i, budget in enumerate(target):
            # One final choice per output of the comparison. A pair issues
            # one provisional value, then revises upon learning that bit.
            best = None
            for final in product(menus[6], repeat=2):
                arcs = []
                for p in sorted(set(pairs)):
                    allowed = []
                    for bit in (0, 1):
                        starts = [
                            menus[a - 1][0]
                            for j, (a, b, c) in enumerate(inc.ORDERS)
                            if a | b == p and advice[j] == bit
                        ]
                        allowed.append(
                            [
                                y
                                for y in menus[p - 1]
                                if all(
                                    inc.route_bill(x, y, final[bit])[i] <= budget
                                    for x in starts
                                )
                            ]
                        )
                    if not all(allowed):
                        break
                    arcs.append(
                        min(
                            (max((x ^ y).bit_count(), (x ^ z).bit_count()), p, x, y, z)
                            for x in menus[p - 1]
                            for y, z in product(*allowed)
                        )
                    )
                if len(arcs) == 3:
                    sol = max(t[0] for t in arcs), final, arcs
                    if best is None or sol < best:
                        best = sol
            if shared is None:
                assert best and (best[0] == 0) == (
                    inc.values(policy["late"])[i] <= budget
                )
            pay.append(best)
        answers.append([code, n, label, target, pay])
    return answers


def run(times, inputs):
    return dict(
        faces=faces(),
        incidence=incidence(),
        shared={k: incidence(k) for k in inc.prev.ORDER},
    )
