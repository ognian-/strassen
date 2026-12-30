"""Two-interruption tariffs. Compare globally over nonnegative rational fees."""

from functools import cache
from itertools import product

import z3

from ..fiftysix.reserved import KINDS, MODES, dominates, plans, prune, row


@cache
def region(X, Y=None):
    if Y is not None and all(any(dominates(b, a) for b in Y) for a in X):
        return []
    f, w, g, h, D, t, *prices = z3.Reals("f w g h D t p0 p1 p2 p3 p4")
    solver = z3.SolverFor("QF_LRA")
    variables = [f, w, g, h, D, t, *prices]
    solver.add(*(v >= 0 for v in variables))

    def wins(K, p, bounds):
        def cheap(item):
            a, b, c, d, e, l = item
            value = a + b * p + c * f + d * w + e * g + l * h
            return z3.And(*(value < R for R in bounds))

        return z3.Or(*(z3.And(*(cheap(i) for i in policy)) for policy in K))

    if Y is None:
        for i, p in enumerate(prices):
            if i:
                solver.add(prices[i - 1] < p)
            win = wins(X, p, (5 + f + 3 * p, 5 + f + p + D))
            solver.add(win if i % 2 == 0 else z3.Not(win))
    else:
        p = prices[0]
        solver.add(wins(X, p, (t,)), z3.Not(wins(Y, p, (t,))))
    result = solver.check()
    assert result in (z3.sat, z3.unsat)
    if result == z3.unsat:
        return []
    model = solver.model()
    return [str(model.eval(v, model_completion=True)) for v in variables]


def menus():
    # Simultaneous relabeling of duplicated jobs preserves every charge.
    panels = []
    families = {}
    # Match OR separate the two identical demands.
    for req, S in ((2, (0, 1)), (2, (0, 2)), (3, (0, 1)), (3, (1, 2))):
        for mode in MODES:
            for a, b in product(range(1, 4), repeat=2):
                front = []
                for kind in KINDS:
                    K = tuple(sorted(plans(req, S, kind, mode, a, b)))
                    families.setdefault(K, len(families))
                    front.append(K)
                panels.append(
                    [
                        req,
                        S,
                        mode,
                        a,
                        b,
                        [families[k] for k in front],
                        region(front[3], front[2]),
                    ]
                )
            prune.cache_clear()
            row.cache_clear()
    return {"frontiers": [[K, region(K)] for K in families], "cases": panels}


def witnesses():
    # The full rational search above is optional. Rebuild only the three
    # finite policy frontiers needed by the two separating fee laws.
    from fractions import Fraction as Q

    supplied = []
    for req, S, kind, mode in (
        (3, (1, 2), "busy", "job"),
        (2, (0, 1), "busy", "once"),
        (2, (0, 1), "first", "once"),
    ):
        K = plans(req, S, kind, mode, 2, 1)

        def price(p, f, w, g, K=K):
            return min(
                max(a + b * p + c * f + d * w + e * g for a, b, c, d, e, l in policy)
                for policy in K
            )

        if req == 3:
            sample = []
            f = Q(14, 13)
            for p in (Q(1, 6), Q(77, 78), Q(79, 78), Q(41, 39), Q(29, 26)):
                low = price(p, f, 0, 0)
                hit = 5 + f + min(3 * p, p + Q(80, 39))
                sample.append([str(p), str(low), str(hit), low < hit])
            assert [v[-1] for v in sample] == [True, False, True, False, True]
        else:
            amount = price(0, 3, Q(1, 3), 3)
            assert amount == (17 if kind == "busy" else Q(47, 3))
            sample = str(amount)
        supplied.append([req, S, kind, mode, list(K.items()), sample])
    return supplied
