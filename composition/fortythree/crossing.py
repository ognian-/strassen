"""Replay all three-entry H4 corrections in projected physical orders."""

from itertools import product, permutations
import numpy as np
from ..fortytwo.crossing import sites, measure
from .common import get, past


def run(times, inputs):
    # Every calendar gets at least three sign changes per multiplicity.
    # Appending a centre on a superset is a stronger lower bound.
    keys = (18, 19, 20, 21)
    controls = []
    resident = [
        dict((j, value) for j, value, *_ in row if j >= 0) for row in past(40, "signs")
    ]
    for i, (tested, priced) in enumerate(
        zip(get("walsh", inputs), get("signs", inputs))
    ):
        orders, _, bank = past(40, "walsh")[i][0]
        dup = [
            {j for j, (row, *_) in enumerate(bank) if k in row}
            for k in range(len(orders))
        ]
        rows = []
        for o, g in tested:
            C = set(g)
            D = [j for j, x in enumerate(dup) if x == C]
            if not D:
                z, j = min(
                    (r[1], j)
                    for j, (q, k, r) in enumerate(priced)
                    if C <= set(next(v for t, v in tested if t == q))
                )
            else:
                z, j = min(resident[i][k] for k in D), -1
            rows.append([len(g), D, j, z])
        controls.append([len(bank), rows])
    v = sites(4)
    terms = [(x, tuple(s * t for t in y)) for x, y, s in product(v, v, [-1, 1])]
    forms = np.array([np.outer(x, y).ravel() for x, y in terms], dtype=np.int16)
    target = np.array(
        [(-1) ** ((i & j).bit_count()) for i, j in product(range(4), repeat=2)],
        dtype=np.int16,
    )
    pairs = []
    for i, f in enumerate(forms):
        gaps = target - f - forms[i:]
        for j in np.nonzero(np.count_nonzero(gaps, axis=1) == 3)[0]:
            pairs.append((i, int(i + j), gaps[j]))
    prices = []
    for p in permutations(range(4)):

        def price(t):
            return measure([tuple(q[j] for j in p) for q in t])

        def score(t):
            a, b, g = t
            repair = sum(
                abs(int(g[4 * x + y])) * (1 + abs(p.index(x) - p.index(y)))
                for x, y in product(range(4), repeat=2)
            )
            return price(terms[a]) + price(terms[b]) + repair, repair, a, b

        best = min(map(score, pairs))
        bill, repair, a, b = best
        gap = target - forms[a] - forms[b]
        assert np.count_nonzero(gap) == 3 and np.array_equal(
            forms[a] + forms[b] + gap, target
        )
        prices.append([p, bill, repair, [terms[a], terms[b]], gap.tolist()])

    def project(o):
        return tuple(keys.index(i) for i in o if i in keys)

    calendars = []
    for i, panel in enumerate(get("signs", inputs)):
        orders = past(40, "walsh")[i][0][0]

        def offer(o, cost):
            p = project(o)
            _, bill, repair, *_ = next(t for t in prices if t[0] == p)
            return [cost + bill, cost, bill, repair, p]

        calendars.append(
            [
                min(offer(o, resident[i][k]) for k, o in enumerate(orders)),
                min(offer(o, r[1]) for o, _, r in panel),
            ]
        )
    return dict(pairs=len(pairs), controls=controls, prices=prices, calendars=calendars)
