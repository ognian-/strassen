"""Conditional issue, signed cube repair and order information."""

from collections import Counter
from functools import lru_cache, reduce
from itertools import combinations, permutations, product
from operator import or_
from time import perf_counter

from ..twentysix import incidence as old
from .common import get

ROUTES = tuple(permutations((1, 2, 4)))
ORDER = tuple(
    sum(1 << j for j, r in enumerate(ROUTES) if r.index(a) < r.index(b))
    for a, b in combinations((1, 2, 4), 2)
)


def alternatives(paths):
    # At most 36 choices of one cheapest mask per order, before
    # deduplication. Use the complete minimizer menus throughout.
    bills = Counter()
    for offer in product(*paths):
        family = set(offer)
        bills[len(family), sum(map(int.bit_count, family)), reduce(or_, family).bit_count()] += 1
    best = min(bills)
    return best, bills[best], min(b[1] for b in bills), min(b[2] for b in bills)


def queries(paths):
    masks = sorted(set.union(*(set(x) for x in paths)))
    owners = [sum(1 << j for j, p in enumerate(paths) if m in p) for m in masks]

    def common(x):
        return any(not x & ~z for z in owners)

    @lru_cache(None)
    def tree(x):
        if common(x):
            return 0, -1
        return min((1 + max(tree(x & t)[0], tree(x & ~t)[0]), t) for t in ORDER if x & t and x & ~t)

    adaptive, label = tree(63)

    def static(tests):
        cells = {63}
        for t in tests:
            cells = {m for s in cells for m in (s & t, s & ~t) if m}
        return all(common(m) for m in cells)

    fixed = next(w for n in range(4) for w in combinations(ORDER, n) if static(w))
    # Whether learning one position suffices. Distinguish the three
    # different arrival times of that observation.
    know = sum(
        1 << i
        for i in range(3)
        if all(common(sum(1 << j for j, r in enumerate(ROUTES) if r[i] == x)) for x in (1, 2, 4))
    )
    return adaptive, len(fixed), know, label


def price(r):
    key, addr, menus, gain, checks, paths, joint = r
    # The seven-chart alternative after any answer is the cheapest
    # extension of the *actually supplied mask* on each chart.
    assert joint == old.old.combine(*menus)
    final = old.minimum(menus[-1])
    cheapest = []
    for route, (masks, eligible) in zip(ROUTES, paths):
        a, b, c = route
        seq = [menus[x - 1] for x in (a, a | b, 7)]
        assert masks == old.minimum(old.old.combine(*seq))
        assert eligible == [m for m in final if all(any(not x & ~m for x in s) for s in seq)]
        cheapest.append(masks)
    (n, total, union), choices, anytotal, anyunion = alternatives(cheapest)
    assert union >= joint[0].bit_count()
    dep, fixed, know, label = queries(cheapest)
    assert (n - 1).bit_length() <= dep <= fixed
    adds = []
    for m in sorted(set.union(*(set(x) for x in cheapest))):
        extra = [min((x & ~m).bit_count() for x in s) for s in menus]
        assert min((x & ~m).bit_count() for x in joint) >= max(extra)
        adds.append([m, *extra, (joint[0] & ~m).bit_count()])
    eq = all(x for _, x in paths)
    shared = bool(set.intersection(*(set(x) for _, x in paths)))
    return [
        int(eq),
        int(shared),
        n,
        total,
        union,
        choices,
        anytotal,
        anyunion,
        (n - 1).bit_length(),
        dep,
        fixed,
        know,
        label,
        adds,
    ]


def stats(data):
    return dict(
        count=len(data),
        prices=sorted(Counter((z[2], *z[8:12]) for z in data).items()),
        totals=[sum(z[k] for z in data) for k in range(2, 11)],
        extra=sorted(Counter((max(x[1:8]), x[-1]) for z in data for x in z[-1]).items()),
        nonunique=sum(z[5] > 1 for z in data),
        conditional_sum=sum(z[3] > z[6] for z in data),
        conditional_union=sum(z[4] > z[7] for z in data),
    )


def run(times, inputs):
    panel = get("incidence")
    # Repeat every literal signed triple, all seven projections and all
    # routes, starting again from the XXV columns and bases.
    replay = old.run(times, inputs)
    out = {}
    for k in ("incidence", "digits"):
        started = perf_counter()
        assert replay[k] == panel[k]
        data = [price(r) for r in panel[k]["records"]]
        subset = [x for x in data if x[0] and not x[1]]
        assert len(subset) == (3434 if k == "incidence" else 0)
        out[k] = dict(
            previous=panel[k]["counts"], all=stats(data), conditional=stats(subset), records=data
        )
        times["questions_" + k] = perf_counter() - started
    return out
