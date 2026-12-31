"""Replay all 25 scalar readings at each of the eighteen forced crossings."""

import json
from itertools import combinations, product
from math import prod

from sympy import sympify

from ..fiftyseven._magnitudes import signed_panels
from ..fiftyseven._singlecell import sign
from ._realpairs import domain, equations, field

REQUIRES = ("realcells",)


def check(key, w, dim, record):
    K = field()
    solution, _, _, [[x], [y]] = record
    R, *gens = domain(dim)
    eq, avoid, _, weights, scale, anchor = equations(4, w, R, gens)
    env = [K.from_sympy(sympify(t)) for t in solution[-len(gens) :]]

    def val(p):
        return sum(
            K.convert(int(coef))
            * prod(q**e for e, q in zip(idx, env, strict=True) if e)
            for idx, coef in p.items()
        )

    X = [tuple(map(val, v)) for v in weights]
    t = 4 * val(scale)
    assert all(map(val, avoid)) and not any(map(val, eq))
    E = [divmod(t, 16) for t in w] + [x, y]

    def norm(a):
        return str(K.to_sympy(a / t).expand())

    def orient(v):
        return (v[1], -v[0])

    def pieces(i, j, r=False):
        a, b = X[i], X[j]
        if r:
            a, b = orient(a), orient(b)
        return [
            [a[k] * b[l] * sign(u, v) for l, v in enumerate(E[j])]
            for k, u in enumerate(E[i])
        ]

    def price(i, j, r=False):
        return sum(map(sum, pieces(i, j, r)))

    def extend(i):
        # Recover the missing pair from scalar and annihilator constraints
        # by a second, affine, two-column elimination.
        other = list(range(4, 8) if i == 8 else range(4))
        a, b = E[i]
        rows = []
        for j in other:
            x, y = E[j]
            rows.append(
                [X[j][0] * sign(x, k) + X[j][1] * sign(y, k) for k in (a, b)] + [t]
            )
        F = signed_panels(other, X, anchor[::-1] if i == 8 else anchor, w)[1]
        rows.extend([[f[b], -f[a], K.zero] for f in F])
        for (c, d, e), (u, v, g) in combinations(rows, 2):
            det = c * v - u * d
            if det:
                q = (e * v - g * d) / det
                r = (c * g - u * e) / det
                assert q and r and all(l * q + m * r == n for l, m, n in rows)
                X.append((q, r))
                return
        raise AssertionError("ambiguous support")

    extend(8)
    extend(9)
    a, b = anchor
    for i, j in product((0, 1, 2, 3, 8), (4, 5, 6, 7, 9)):
        if (i, j) == (8, 9):
            continue
        assert price(i, j) == t
        assert price(i, j, True) * price(a, b, True) == price(i, b, True) * price(
            a, j, True
        )
    h = pieces(8, 9)
    assert price(8, 9) == -3 * t
    values = [v / t for r in h for v in r]
    assert values.count(-K.one) == 2
    roots = [v for v in values if v != -K.one]
    assert sum(roots) == -K.one and prod(roots) == -K.one
    assert (values[0] == -K.one) == (values[3] == -K.one)
    predicted = price(8, b, True) * price(a, 9, True) / price(a, b, True)
    return {
        "list": key,
        "root": solution,
        "slots": [x, y],
        "entries": [[norm(z) for z in r] for r in h],
        "extra": [[str(K.to_sympy(z).expand()) for z in p] for p in X[-2:]],
        "complement": [norm(predicted), norm(price(8, 9, True))],
    }


def run(times=None, inputs=None):
    rows = json.loads((inputs / "realcells.json").read_text())["checks"]
    result = []
    for key, w, d, r in rows:
        if r[0] != "finite":
            continue
        for record in r[1]:
            if record[1] == "direct":
                result.append(check(key, w, d, record))
    assert len(result) == 18
    return result
