"""Five-mode observations and clocks on direction packets."""

import json
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from math import gcd, lcm

from ..campaign13 import ARCHIVE
from ..thirteen.fox import determinant
from ..twelve.fox import clock_rows, rank, x


def kernel(rows):
    piv = {}
    width = len(rows[0])
    for row in rows:
        a = list(map(Q, row))
        for i, b in piv.items():
            a = [v - a[i] * w for v, w in zip(a, b)]
        if any(a):
            k = next(i for i, v in enumerate(a) if v)
            piv[k] = [v / a[k] for v in a]
    out = []
    for i in range(width):
        if i in piv:
            continue
        a = [Q(int(i == j)) for j in range(width)]
        for k, r in reversed(piv.items()):
            a[k] = -sum(v * w for v, w in zip(a, r))
        d = lcm(*(q.denominator for q in a))
        b = [int(q * d) for q in a]
        if any(x.evaluate(b, rows)) or gcd(*b) != 1:
            raise ArithmeticError("nullspace")
        out.append(b)
    return out


def hessian(types, vec):
    g = [[0] * 5 for _ in range(5)]
    for (a, b), v in zip(types, vec):
        g[a - 1][b - 1] = g[b - 1][a - 1] = v * (1 + (a == b))
    return g


def minors(matrices):
    # Evaluate the cubic minors of a symmetric matrix pencil on ten points.
    # Full rank would make their span all cubics in the three coefficients.
    triples = list(combinations(range(4), 3))

    def values(abc):
        g = [[sum(matrices[k][i][j] for k in abc) for j in range(4)] for i in range(4)]
        return [
            determinant([[g[i][j] for j in t] for i in s])
            for s, t in combinations_with_replacement(triples, 2)
        ]

    return [values(v) for v in combinations_with_replacement(range(3), 3)]


def bounded(types, rows):
    profiles = list(product(range(4), repeat=5))[1:]
    # A signed difference of corresponding packed observations has
    # every digit strictly below the radix in absolute value.
    radix = 1 + 36 * max(sum(map(abs, r)) for r in rows)
    packed = [sum(a * radix**j for j, a in enumerate(col)) for col in zip(*rows)]
    m = [[0] * 5 for _ in range(5)]
    for (i, j), v in zip(types, packed):
        m[i - 1][j - 1] = m[j - 1][i - 1] = v
    seen = {}
    collisions = 0
    for i, u in enumerate(profiles):
        a, b, c, d, e = x.evaluate(u, m)
        for v in profiles[i:]:
            obs = a * v[0] + b * v[1] + c * v[2] + d * v[3] + e * v[4]
            w = 0
            for j, k in types:
                w = w * 19 + u[j - 1] * v[k - 1] + (u[k - 1] * v[j - 1] if j != k else 0)
            if seen.setdefault(obs, w) != w:
                collisions += 1
    return dict(
        bound=3,
        pairs=len(profiles) * (len(profiles) + 1) // 2,
        observations=len(seen),
        collisions=collisions,
    )


def clocks(inputs):
    before = json.loads((ARCHIVE / "wires.json").read_text())["partitions"]
    w = json.loads((inputs / "wires.json").read_text())
    panel = {str(c["packet"][1]): (c["zero"], c["packet"]) for c in w["balanced"]}
    zero = json.loads((inputs / "wire_powers.json").read_text())["partial"]["zero_slice"]
    for k, r in before.items():
        p = list(map(sum, zip(*(b["packet"] for b in r["blocks"]))))
        if k in zero:
            panel[k] = (zero[k], p)

    def clock(weights):
        # The second clock has one mode of unit exponent.
        a = [i for i, n in enumerate(weights) for _ in range(n)]
        j = x.clock_product(a, [1])
        if Q(j["integer"][1]) != -x.RATE * (sum(a) + len(a)):
            raise ArithmeticError("slope")
        return dict(multiplicities=weights, slope=sum(a), jet=j)

    return {k: [clock(r), clock(p)] for k, (r, p) in panel.items()}


def run(times, inputs):
    types, radicals, rows, ranks = clock_rows(5)
    n = len(radicals)
    k = kernel(rows[: 2 * n])
    h = [hessian(types, v) for v in k]
    v = kernel(rows[: 3 * n])
    z = [1, 2, 3, 4, 5]
    gradients = [x.evaluate(z, g) for g in h]
    if any(any(r) for r in gradients[:3]) or sum(a * b for a, b in zip(z, gradients[3])) != -12:
        raise ArithmeticError("gradient")
    g = hessian(types, v[0])
    if len(v) != 1 or any(x.evaluate(z, g)) or rank(g) != 3:
        raise ArithmeticError("third order")
    m = minors(h[:3])
    if rank(m) != 10:
        raise ArithmeticError("cubic span")
    return dict(
        types=types,
        radicals=radicals,
        rows=rows,
        ranks=ranks,
        two=k,
        three=v,
        gradients=gradients,
        minors=m,
        cubic_rank=rank(m),
        bounded=bounded(types, rows[: 2 * n]),
        clocks=clocks(inputs),
    )
