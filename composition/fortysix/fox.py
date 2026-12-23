"""Find the exact meeting point of three signed levels and verify globally."""

from fractions import Fraction as F
from itertools import combinations, product

from ..fortythree import fox
from ..fortythree import insurance as ins
from .common import get


def forms(i, t):
    H, _, banks = ins.covers()
    S = banks[i]
    vectors = [ins.direction(F(x), F(y)) for x, y in [(0, 0), (1, 0), (0, 1)]]
    rows = ins.old.f.bank() + ins.old.extra(sorted(S))
    for j in t:
        if H[j] not in S:
            rows += ins.old.extra([H[j]])
    for z in rows:
        a, b, c = [ins.old.f.x.x.dot(z, w) for w in vectors]
        yield a, b - a, c - a


def val(f, x, y):
    a, b, c = f
    return a + x * b + y * c


def vertex(i, t):
    bank = list(forms(i, t))

    def score(x, y):
        v = sorted(abs(val(r, x, y)) for r in bank)
        return v[-5] / v[-1]

    points = []
    for a, b, c in combinations(range(len(bank)), 3):
        for f, g in product((1, -1), repeat=2):
            (p, q, r), (s, t, u) = [
                [m - sign * n for m, n in zip(bank[a], bank[j])]
                for j, sign in ((b, f), (c, g))
            ]
            d = q * u - t * r
            if d:
                h, k = (r * s - u * p) / d, (p * t - q * s) / d
                if 0 <= h <= 1 and 0 <= k <= 1:
                    points.append((score(h, k), h, k, (a, b, c, f, g)))
    price, h, k, trip = min(points)
    return price, h, k, trip, len(points)


def run(times, inputs):
    hist = get("fox")
    _, i, t, *_ = hist["cuts"][-1]
    pool, _, sweep = fox.reader()
    bounds = [F(1)] * len(pool)
    for X, Y, *_ in hist["log"]:
        bounds = [min(v, F(z[0])) for v, z in zip(bounds, sweep(F(X), F(Y), pool)[0])]
    log = []
    for _ in range(24):
        price, h, k, trip, n = vertex(i, t)
        prev = max(bounds)
        used = [j for j, z in enumerate(bounds) if z >= price]
        values, _ = sweep(h, k, [pool[j] for j in used])
        for j, r in zip(used, values):
            bounds[j] = min(bounds[j], F(r[0]))
        best = max(bounds)
        ties = [t for t, z in zip(pool, bounds) if z == best]
        from ._cover import certify

        checked = set()
        proof = certify(ties[0], best, checked)
        log.append(
            dict(
                bank=i,
                survivors=t,
                trip=trip,
                vertices=n,
                point=[str(h), str(k)],
                price=str(price),
                upper=str(best),
                pool=len(used),
                ties=ties,
                proof=proof,
            )
        )
        if proof[3] is None:
            log[-1]["other_ties"] = [
                certify(choice, best, checked) for choice in ties[1:]
            ]
            log[-1]["verified_pairs"] = len(checked)
            break
        if best >= prev and len(log) > 1 and ties == log[-2]["ties"]:
            break
        _, i, t, *_ = proof
    log[-1]["upper_cover"] = verify_upper(log)
    return log


def verify_upper(log):
    """Test the final point first and retain an explicit cover of the other purchases."""
    pool, _, sweep = fox.reader()
    best = F(log[-1]["upper"])
    ties = set(map(tuple, log[-1]["ties"]))
    records = []
    for i in (3, 2, 1):
        rows, _ = sweep(*map(F, log[i]["point"]), pool)
        below = [F(t[0]) for t in rows if F(t[0]) < best]
        equal = [p for p, t in zip(pool, rows) if F(t[0]) == best]
        if i == 3:
            assert ties <= set(equal)
        records.append(
            [i + 1, len(pool), len(below), str(max(below, default=F(0))), len(equal)]
        )
        pool = [p for p, t in zip(pool, rows) if F(t[0]) >= best]
    assert set(pool) == ties
    return records
