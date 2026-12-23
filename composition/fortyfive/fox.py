"""Reprice every purchase against the five known points, then separate a new maximizer."""

from fractions import Fraction as F

from ..fortythree import fox, insurance
from .common import get, past


def run(times, inputs):
    pool, (a, b), sweep = fox.reader()
    points = [
        (F(0), F(0)),
        (a, b),
        tuple(map(F, past(43, "separator")["points"][-1][:2])),
    ]
    points.extend(tuple(map(F, r[3][0])) for r in get("fox"))
    bounds = [F(1)] * len(pool)
    log = []
    for x, y in points:
        scores, n = sweep(x, y, pool)
        bounds = [min(v, F(row[0])) for v, row in zip(bounds, scores)]
        log.append([str(x), str(y), n, str(max(bounds)), bounds.count(max(bounds))])
    cuts = []
    for _ in range(5):
        best = max(bounds)
        ties = [t for t, v in zip(pool, bounds) if v == best]
        proof = insurance.run(times, inputs, dict(price=str(best), best=ties[:1]))[0]
        if not proof[3]:
            cuts.append(proof)
            break
        (d, a, b), upper = proof[3]
        assert F(upper) < best
        # Round a proposed cut only if the resulting rational point
        # still rejects this bank at the old price.
        for scale in [10**15, 10**24, d]:
            x, y = F(a * scale // d, scale), F(b * scale // d, scale)
            if F(sweep(x, y, ties[:1])[0][0][0]) < best:
                break
        else:
            raise AssertionError
        scores, n = sweep(x, y, pool)
        bounds = [min(v, F(row[0])) for v, row in zip(bounds, scores)]
        log.append([str(x), str(y), n, str(max(bounds)), bounds.count(max(bounds))])
        cuts.append([*proof[:3], str(upper), proof[-1]])
    return dict(
        count=len(pool),
        log=log,
        cuts=cuts,
        ties=[t for t, v in zip(pool, bounds) if v == max(bounds)],
    )
