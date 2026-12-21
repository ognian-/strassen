"""Revisions of pivot issues at every prefix of a signed deletion cube."""

from collections import Counter
from functools import reduce
from itertools import product
from operator import and_, or_
from time import perf_counter

from ..twentyseven import incidence as prev
from .common import XXVI, get

ARMS = (1, 2, 4)
ORDERS = prev.ROUTES
PRICES = ("sum", "peak", "with_first")


def designs(label):
    one = (0,) * 6
    route = tuple(range(6))
    pairs = tuple(a | b for a, b, c in ORDERS)
    plans = {
        "order": (route, route, route),
        "prefix": (route, route, route),
        "ordered_fixed": (one, route, one),
        "pairs": (pairs, pairs, route),
        "unordered": (one, pairs, one),
    }
    if label != -1:
        advise = tuple((label >> j) & 1 for j in route)
        plans["advised"] = advise, tuple(zip(pairs, advise)), advise
        plans["late"] = one, pairs, advise
    return plans


def route_bill(x, y, z):
    a = (x ^ y).bit_count()
    b = (y ^ z).bit_count()
    return a + b, max(a, b), x.bit_count() + a + b


def possibilities(menus, design, allowed):
    component, second, final = design
    for g in dict.fromkeys(component):
        paths = [i for i in range(6) if component[i] == g]
        lists = {}
        keys = []
        for i in paths:
            a, b, _c = ORDERS[i]
            assert len(menus[a - 1]) == 1
            r, t = (0, second[i]), (1, final[i])
            lists[r] = menus[(a | b) - 1]
            opts = allowed[i] if allowed else menus[6]
            lists[t] = tuple(sorted(set(lists.get(t, opts)) & set(opts)))
            keys.append((a, r, t))
        choices = []
        for issue in product(*lists.values()):
            supply = dict(zip(lists, issue))
            orders = tuple((menus[a - 1][0], supply[r], supply[t]) for a, r, t in keys)
            cost = tuple(map(max, zip(*(route_bill(*z) for z in orders))))
            choices.append((cost, orders))
        assert choices
        yield paths, choices


def solve(menus, design, allowed=None):
    panels = list(possibilities(menus, design, allowed))
    prices = []
    for j in range(3):
        value = max(min(c[j] for c, p in choices) for paths, choices in panels)
        total = 1
        issued = [None] * 6
        common = (1 << 40) - 1
        some = forced = 0
        for paths, choices in panels:
            good = [p for c, p in choices if c[j] <= value]
            total *= len(good)
            touched = [reduce(or_, (s for row in p for s in row)) for p in good]
            some |= reduce(or_, touched)
            forced |= reduce(and_, touched)
            for i, local in zip(paths, zip(*good)):
                issued[i] = [
                    list(local[0]),
                    *[[reduce(and_, v), reduce(or_, v)] for v in zip(*local)],
                ]
                common &= issued[i][-1][0]
        prices.append([value, total, forced, some, common, issued])
    return prices


def values(p):
    return [v[0] for v in p]


def cost(plan):
    return {k: [v[0] for v in series] for k, series in plan.items()}


def evaluate(menus, label, paths):
    cheap = tuple(tuple(prev.old.minimum(list(s))) for s in menus)
    assert all(len(menus[i - 1]) == 1 for i in ARMS)
    cases = []
    for lits in dict.fromkeys((cheap, menus)):
        schedules = designs(label)
        plans = {k: solve(lits, f) for k, f in schedules.items() if k != "prefix"}
        # Every first menu is a singleton. An ordered pair already
        # identifies the third deletion, so prefix = advance order.
        if label != -1:
            plans["library"] = solve(lits, schedules["advised"], paths)
        for t in range(3):
            assert plans["order"][t][0] <= min(plans[k][t][0] for k in plans)
            assert plans["unordered"][t][0] >= max(
                plans[k][t][0] for k in plans if k != "library"
            )
        cases.append(plans)
    fixed = [
        [mask, [*values(solve(cheap, designs(-1)["unordered"], ((mask,),) * 6))]]
        for mask in cheap[6]
    ]
    return {
        "local": cheap,
        "all": menus,
        "label": label,
        "policy": cases,
        "fixed": fixed,
    }


def run(times, inputs):
    panel = get("incidence", XXVI)
    old = get("incidence")
    results = {}
    for name in ("incidence", "digits"):
        started = perf_counter()
        keys = {}
        records = []
        catalog = []
        exceptional = []
        for j, (r, q) in enumerate(
            zip(panel[name]["records"], old[name]["records"], strict=True)
        ):
            assert prev.price(r) == q
            flag = q[0] and not q[1]
            label = q[12] if flag else -1
            if flag:
                assert q[9] == 1 and label in prev.ORDER
            menus = tuple(map(tuple, r[2]))
            paths = tuple(tuple(x[0]) for x in r[5]) if flag else None
            code = keys.setdefault((menus, label, paths), len(keys))
            if code == len(catalog):
                catalog.append(evaluate(menus, label, paths))
            records.append([code, int(flag)])
            if flag and any(z[-1] == 2 for z in q[-1]):
                exceptional.append([j, code, [z[0] for z in q[-1] if z[-1] == 2]])

        def stats(rows, position, catalog=catalog):
            hist = Counter()
            detail = Counter()
            easier = Counter()
            ties = Counter()
            for code, flag in rows:
                policies = catalog[code]["policy"]
                current = policies[position]
                for k, v in current.items():
                    hist[k, tuple(values(v))] += 1
                    for i, (fee, n, forced, some, *_) in enumerate(v):
                        if n > 1:
                            ties[k, i, forced == some] += 1
                        if fee < policies[0][k][i][0]:
                            easier[k, i] += 1
                    detail[
                        k, tuple(z[0] - x[0] for x, z in zip(current["order"], v))
                    ] += 1
            return {
                "bills": sorted(hist.items()),
                "penalty": sorted(detail.items()),
                "multiplicity": sorted(ties.items()),
                "saved": sorted(easier.items()),
            }

        target = [z for z in records if z[1]]
        assert (len(target), len(exceptional)) == (
            (3434, 6) if name == "incidence" else (0, 0)
        )
        results[name] = {
            "cases": len(records),
            "conditional": len(target),
            "records": records,
            "catalog": catalog,
            "exceptions": exceptional,
            "all": [stats(records, t) for t in (0, -1)],
            "conflicts": [stats(target, t) for t in (0, -1)],
        }
        times[name] = perf_counter() - started
    return results
