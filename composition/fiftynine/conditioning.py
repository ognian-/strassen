"""Exact unit products and two dated readouts in each similarity frame."""

from fractions import Fraction as F
from itertools import product
from math import isqrt


def root(q):
    r = F(isqrt(q.numerator), isqrt(q.denominator))
    assert r * r == q
    return r


def forms(s, g):
    b = s * s / g
    r = ((1, 1, 1, 1), (1, -1, -1, 1), (0, 1, 0, 0))

    def unit(v):
        return tuple(x / root(sum(z * z for z in v)) for x in v)

    v = tuple(unit(a) for a in r)
    u = tuple(unit((s, z * g, z * b, s)) for z in (1, -1))
    sets = {
        "stable+": (v, [(1, 1, 0), (b, -b, g - b)]),
        "stable-": (v, [(1, 1, 0), (-b, b, g + b)]),
    }
    mu = (g + b) / (2 * s)
    sets["pair"] = (u, [(mu, mu), (s * mu, -s * mu)])
    if g > s:
        lam = 2 * s * (g + b) / (g - b)
        sets["shared"] = (
            (u[0], v[0], v[1]),
            [(0, 1, 1), (lam * mu, -s * (g + s) / (g - s), -s * (g - s) / (g + s))],
        )
    else:
        assert u == v[:2]
    meters = {}
    for name, (bank, rows) in sets.items():
        ans = (1, 0, 0, 1), (0, g, b if name in ("pair", "stable+") else -b, 0)
        for t in bank:
            assert sum(v * v for v in t) == 1 and t[0] * t[3] == t[1] * t[2]
        for x, y in zip(ans, rows, strict=True):
            for i, z in enumerate(x):
                assert sum(r * c[i] for r, c in zip(y, bank, strict=True)) == z
        meters[name] = [sum(map(abs, y)) for y in rows]
    return sets, meters


def joint(m, k, s, g):
    b = s * s / g
    bank, cost = forms(s, g)
    lo = g + 3 * b
    mu = (g + b) / (2 * s)
    nu = cost["shared"][1] if g > s else None
    gain = 2 * k + 2 * (m - k) * mu
    assert cost["stable-"] == [2, lo] and lo <= 2
    assert cost["pair"] == [2 * mu, g + b]
    if nu is None:
        p = 2 * m + k
    else:
        assert nu == (g * g + s * s) * (g + s) / (g * (g - s)) and nu > lo
        p = 3 * k + min(m - k, (m * (2 - lo)) // (nu - lo))
    feasible = []
    if nu is not None:
        for j in range(m - k + 1):
            if (m - j) * lo + j * nu <= 2 * m:
                feasible.append(3 * k + j)
        assert max(feasible) == p

    j = p - 3 * k if g > s else 0
    plus = ["stable+"] * k + ["pair"] * (m - k)
    minus = ["stable-"] * k + ["shared"] * j + ["stable-"] * (m - k - j)

    def address(tags):
        return {(i, z) for i, key in enumerate(tags) for z in bank[key][0]}

    x = address(plus)
    y = address(minus)
    # A stable and a spectral basis can coincide only at the balanced frame.
    assert len(x) == 2 * m + k and len(y) == 3 * m and len(x & y) == p

    def worst(tags):
        return max(sum(cost[key][i] for key in tags) for i in range(2))

    assert worst(plus) == gain and worst(minus) == 2 * m
    next_due = None if nu is None or j == m - k else (m - j - 1) * lo + (j + 1) * nu
    assert next_due is None or next_due > 2 * m
    return [m, k, s, g, mu, lo, nu, gain, p, 2 * m, next_due]


def run(times, inputs):
    rows = []
    for s in (F(1, 100), F(1, 10), F(1, 4), F(1, 2)):
        for g in sorted({s, F(1), (1 + s) / 2, s * F(4, 3)}):
            for m in (1, 2, 3, 4, 8, 11, 30):
                rows.extend(joint(m, k, s, g) for k in range(m + 1))
    records = []
    for s, g in product([F(1, 4)], [F(1, 4), F(1, 3), F(1)]):
        bank, levels = forms(s, g)
        records.append(
            {
                "s": s,
                "g": g,
                "bank": bank,
                "gain": levels,
                "prices": [joint(8, k, s, g) for k in (0, 2)],
            }
        )
    return {"frames": records, "terms": rows}
