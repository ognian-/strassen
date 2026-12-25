"""Two simultaneous patches on the decisive source group, with identical books."""

from collections import Counter
from itertools import combinations

from ._components import pieces, rec, subset
from ._rdic import Catalogue, paint
from .rdic import SPECIAL


def solve(v, R):
    cases = Counter()
    examples = {}
    prices = {}
    on = Counter()
    for (a, i, x), (b, j, y) in combinations(R, 2):
        u, _Pu, *_ = v.trials[i]
        t, _Pt, *_ = v.trials[j]
        if u == t:
            on["same"] += 1
            continue
        inter = v.cone[u] & v.cone[t]
        if not inter:
            on["apart"] += 1
            actual = x + y
        else:
            answer = v.evaluate((i, j), require_same=True)
            if answer is None:
                on["changed"] += 1
                continue
            assert answer[0] == v.extra
            actual = answer[1] - v.bill
            on["serial" if t in v.cone[u] else "converge"] += 1
        e = actual - x - y
        cases[e] += 1
        prices[actual] = prices.get(actual, 0) + 1
        rec = (actual, x, y, i, j)
        if e not in examples or rec < examples[e]:
            examples[e] = rec
    data = []
    for e, record in sorted(examples.items()):
        actual, x, y, i, j = record
        trace = []
        assert v.evaluate([i, j], trace) == (v.extra, v.bill + actual)
        data.append([e, record, [v.trials[z][:2] for z in [i, j]], trace])
    return {
        "all": sorted(on.items()),
        "spectrum": sorted(prices.items()),
        "error": sorted(cases.items()),
        "examples": data,
    }


def run(times, inputs):
    paint.cache_clear()
    src = Catalogue(times)
    family, g, _mx, rank = next(w for w in pieces(src) if tuple(w[1]) == SPECIAL)
    result = []
    for ss in subset(g):
        v, R, _ = rec(family, g, ss, rank)
        evidence = solve(v, R)
        result.append([ss, len(R), v.bill, evidence])
    return result
