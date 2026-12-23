"""Exchange cutting points until the finite upper bound is attained or all current maximizers fail."""

from fractions import Fraction as F

from ..fortythree import fox, insurance
from .common import get


def run(times, inputs):
    z = get("separator")
    pool, (a, b), sweep = fox.reader()
    points = [(F(0), F(0)), (a, b), tuple(map(F, z["points"][-1][:2]))]
    bounds = [F(1)] * len(pool)
    log = []
    for step in range(4):
        for x, y in points[len(log) + 2 if log else 0 :]:
            scores, n = sweep(x, y, pool)
            bounds = [min(v, F(row[0])) for v, row in zip(bounds, scores)]
        best = max(bounds)
        ties = [t for t, v in zip(pool, bounds) if v == best]
        if not step:
            assert best == F(z["new"]) and len(ties) == len(z["ties"])
        proof = insurance.run(times, inputs, dict(price=str(best), best=ties[:1]))[0]
        record = [str(best), ties, proof]
        log.append(record)
        if proof[3] is None:
            break
        d, x, y = proof[3][0]
        p = (F(x, d), F(y, d))
        assert p not in points
        rows, n = sweep(*p, ties)
        record.append([list(map(str, p)), n, rows])
        assert F(rows[0][0]) < best
        points.append(p)
        if all(F(q[0]) < best for q in rows) and step:
            break
    return log
