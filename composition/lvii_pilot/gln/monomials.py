"""Integer measurements of forms and the S5 coefficient control."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial, gcd, lcm, prod

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

BASIS = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
FIVE = (*BASIS, (1, 1, 1), (1, 2, 3))
SIX = (*BASIS, (1, 1, 0), (1, 0, 1), (0, 1, 1))
SEVEN = (*SIX, (1, 1, 1))


def terms(rows):
    k = len(rows[0])
    c = {(0,) * k: 1}
    for r in rows:
        nxt = Counter()
        for exp, w in c.items():
            for i, z in enumerate(r):
                if z:
                    e = exp[:i] + (exp[i] + 1,) + exp[i + 1 :]
                    nxt[e] += z * w
        c = nxt
    return c


def cross(a, b):
    v = tuple(a[i] * b[j] - b[i] * a[j] for i, j in [(1, 2), (2, 0), (0, 1)])
    g = gcd(*v)
    if not g:
        return (0, 0, 0)
    return tuple(i // g for i in v)


def prices(rows):
    k = len(rows[0])
    for s in combinations(range(len(rows)), k - 1):
        if k == 2:
            x, y = rows[s[0]]
            assert gcd(x, y) == 1
            v = y, -x
        else:
            assert k == 3
            v = cross(rows[s[0]], rows[s[1]])
        yield prod(
            abs(sum(x * y for x, y in zip(r, v, strict=True)))
            for i, r in enumerate(rows)
            if i not in s
        )


def panel(rows, d):
    k = len(rows[0])
    exp = [u for u in product(range(d + 1), repeat=k) if sum(u) == d]
    m = sp.Matrix([[a[e] for e in exp] for a in map(terms, combinations(rows, d))])
    factors = [prod(map(factorial, e)) for e in exp]

    def smith(x):
        return [abs(int(i)) for i in smith_normal_form(x, domain=sp.ZZ).diagonal()]

    u = smith(m)
    v = smith(m * sp.diag(*factors))
    assert len(v) == len(exp) and all(v)
    out = {"d": d, "rows": rows, "stripped": u, "smith": v}
    if len(rows) == k + d - 1:
        a = list(prices(rows))
        assert u[-1] == lcm(*a) and v[-1] == factorial(d) * u[-1]
        out["products"] = a
    return out


def exclude_six():
    """Exclude the extra multiplier six on the ternary quartic boundary."""
    unsigned = [v for v in product((1, 2, 3, 6), repeat=3) if 6 % prod(v) == 0]
    signed = [
        (i, r * j, s * k) for i, j, k in unsigned for r, s in product((-1, 1), repeat=2)
    ]
    steps = [0, 0, 0, 0]
    for v, w, x in product(unsigned, signed, signed):
        steps[0] += 1
        cols = tuple(zip(v, w, x, strict=True))
        masks = [(a % 2) * 4 + (b % 2) * 2 + c % 2 for a, b, c in cols]
        if len(set(masks) | {0, 1, 2, 4}) != 7 or 0 in masks or {1, 2, 4} & set(masks):
            continue
        steps[1] += 1
        triples = (*BASIS, *cols)
        if any(
            not (
                z := abs(
                    a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)
                )
            )
            or 6 % z
            for (a, b, c), (d, e, f), (g, h, i) in combinations(triples, 3)
        ):
            continue
        steps[2] += 1
        if all(z and 6 % z == 0 for z in prices(triples)):
            steps[3] += 1
    assert steps[2] and not steps[3]
    return steps


def old_cubic():
    data = ((1, 2, 3), (2, 1, 4), (3, 5, 1))
    v = terms(data)
    assert sum(v.values()) == 378
    out = []
    for key in ("123", "125", "134", "145"):
        u = terms(tuple(SIX[int(i) - 1] for i in key))
        out.append(sum(v[k] * u[k] * prod(map(factorial, k)) for k in v))
    assert out == [88, 138, 152, 238]
    assert out[3] - out[1] - out[2] + out[0] == 6 * v[3, 0, 0]
    return out


S = sorted(
    set().union(*(set(permutations(d)) for d in ((0, 0, 2), (0, 1, 1), (0, 1, 2))))
)


def old_panel(root):
    import json

    a = json.loads(
        (root / "evidence/Schubert-support-multiplicity-residual-v1.json").read_text()
    )
    f = {tuple(r["exponents"]): r["coefficient"] for r in a["Schubert_polynomial"]}
    assert f == {(*v, 3 - sum(v), 0): 1 for v in S} | {(1, 1, 1, 0, 0): 2}
    return len(f)


def fisher(c):
    points = S + [(1, 1, 1)] * c

    def density(fn):
        v = [fn(t) for t in points]
        avg = Fraction(sum(v), len(v))
        return str((Fraction(sum(i * i for i in v), len(v)) - avg**2) / 64)

    x = density(lambda a: a[0] - a[1])
    y = density(sum)
    assert Fraction(x) == Fraction(22, 64 * (12 + c))
    assert Fraction(y) == Fraction(6 * (6 + c), 64 * (12 + c) ** 2)
    return {"multiplicity": c, "difference": x, "total": y}


def run():
    frames = {
        "cubic5": (FIVE, 3),
        "cubic6": (SIX, 3),
        "quartic6": ((*BASIS, (2, 1, 1), (1, 2, 1), (1, 1, 2)), 4),
        "quartic6_at2": ((*BASIS, (2, 1, -1), (-1, 2, 1), (1, -1, 2)), 4),
        "quartic6_at3": ((*BASIS, (3, 1, 1), (1, 3, 1), (1, 1, 3)), 4),
        "quartic7": (SEVEN, 4),
        "binary5": (((1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (3, 2)), 5),
    }
    results = {k: panel(*v) for k, v in frames.items()}
    for k, n in (
        ("cubic5", 36),
        ("cubic6", 6),
        ("quartic6", 288),
        ("quartic7", 24),
        ("binary5", 2160),
    ):
        assert results[k]["smith"][-1] == n
    for p in (2, 3):
        extra = results[f"quartic6_at{p}"]["smith"][-1] // 24
        assert extra % p == 0 and extra % (p * p)
    return {
        "frames": results,
        "exclusion": exclude_six(),
        "pascal": old_cubic(),
        "origin": [fisher(i) for i in (0, 1, 2)],
    }
