"""Both scalar origins in the two smaller span pairs, including special weights."""

from collections import Counter

from ._stars import SEEDS, Guard, coefficients, install, trial


def run(times=None, inputs=None):
    rows = []
    total = Counter()
    for a, b in SEEDS:
        for arrow in install(a, b):
            g = Guard()
            chart = []
            first, failed = trial(a, b, arrow, None, g)
            assert not failed
            total.update(first)
            for t in g.special():
                cnt, failed = trial(a, b, arrow, t, bool)
                assert not failed
                total.update(cnt)
                chart.append([str(t), sorted((str(k), v) for k, v in cnt.items())])
            rows.append(
                {
                    "pairs": [a, b],
                    "arrow": arrow,
                    "checks": len(g.seen),
                    "degree": max(len(coefficients(x)) - 1 for x in g.seen),
                    "generic": sorted((str(k), v) for k, v in first.items()),
                    "special": chart,
                }
            )
    return {"runs": rows, "counts": {str(k): v for k, v in total.items()}}
