"""Price all individual losses at the ends of the 32-swap schedules."""

from collections import Counter, defaultdict
from itertools import combinations

from ..fiftysix import highroute as hr
from ..fiftysix._signed import setup
from ..fortyseven.common import past
from ._defect import Dual, Repairs


def cases(rows):
    a = hr.trail(hr.FIRST, rows, 13)[0]
    dual = Dual(a)
    old = past(56, "highroute")["census"]
    assert tuple(old["missing"][0][0]) == dual.parity
    histories = defaultdict(list)
    schedules = hr.complete_orders(old["roots"], rows)
    for u in schedules:
        for w in hr.rotations(u):
            a, p, h = hr.trail(w, rows, 13)
            dates = tuple(dual.locate(v) for v in a)
            assert sorted(dates) == [-1, -1, *range(30)]
            histories[(p, h[-1])].append((w, dates))
    assert sum(map(len, histories.values())) == 2688
    return dual, histories


def small_core(sets):
    """Minimum empty-intersection subfamily, or a common element."""
    keys = list(sets)
    common = set.intersection(*(set(sets[i]) for i in keys))
    if common:
        return [], min(common)
    for k in range(2, len(keys) + 1):
        for pos in combinations(keys, k):
            if not set.intersection(*(set(sets[i]) for i in pos)):
                return list(pos), None
    raise AssertionError


def short(dual, solver, p, h):
    # Each free case retains exactly the same annihilator modulo two.
    hits = {i: [] for i in sorted(dual.free)}
    for j, q, g, a in solver.children(p, h):
        for k, _, _, b in solver.children(q, g):
            for i, v in hits.items():
                state = dual.advance(i, (0, 0), a)
                assert state is not None
                if dual.advance(i, state, b) is None:
                    v.append((j, k))
    return hits


def solve(rows):
    dual, histories = cases(rows)
    solver = Repairs(dual, rows)
    summary = Counter()
    by_time = defaultdict(Counter)
    details = []
    for (p, h), records in sorted(histories.items()):
        costs = []
        steps = {}
        for i in range(-1, 30):
            path, first, layers = solver.price(p, h, i, 6)
            assert path
            costs.append([i, path, first, layers])
            steps[i] = first
        quote = {i: len(u) for i, u, _, _ in costs}
        for _, seq in records:
            for j, i in enumerate(seq, 1):
                summary[(i in dual.free, quote[i])] += 1
                by_time[j][quote[i]] += 1
        hits = short(dual, solver, p, h)
        assert all(
            sorted({x[0] for x in hits[i]}) == steps[i] and quote[i] == 2 for i in hits
        )
        conflict = small_core(hits)
        common = small_core({i: steps[i] for i in hits})
        whole = small_core({i: steps[i] for i in range(30)})
        w, dates = min(records)
        details.append(
            {
                "word": w,
                "order": p,
                "height": h,
                "dates": dates,
                "copies": len(records),
                "costs": costs,
                "free_words": [[i, a] for i, a in hits.items()],
                "free_start": common,
                "free_plan": conflict,
                "any_start": whole,
            }
        )
    return {
        "B": dual.basis,
        "dual": dual.C,
        "free": sorted(dual.free),
        "parity": dual.parity,
        "totals": [[*k, v] for k, v in sorted(summary.items())],
        "calendar": [[j, sorted(c.items())] for j, c in sorted(by_time.items())],
        "ends": details,
    }


def run(times, inputs):
    return solve(setup(8)[3])
