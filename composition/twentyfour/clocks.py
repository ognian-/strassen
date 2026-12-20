"""Exact ambiguity on the finite chart menu and reciprocal rank intervals."""

import json
from itertools import permutations, combinations
from math import factorial
from ..campaign23 import ARCHIVE
from ..twentythree import clocks as prev, fox
from ..twentythree.clocks import SCALE as S


def measure(matrix, h):
    total = sum(h)

    def row(r):
        return [sum(c * v[t] for c, v in zip(h, r)) // total + t for t in (0, 1)]

    return [row(r) for r in matrix]


def radius(rows):
    # Minimum max-norm ball meeting all centres. The coordinatewise
    # midpoint of the extreme readings realizes this bound.
    def spread(t):
        return max(max(r[t] for r in group) - min(r[1 - t] for r in group) for group in zip(*rows))

    return [max(0, spread(0) // 2), spread(1) // 2 + 1] if len(rows) > 1 else [0, 0]


def determinant(mat):
    n = len(mat)
    lo = hi = 0
    for perm in permutations(range(n)):
        sign = (-1) ** sum(t > v for i, t in enumerate(perm) for v in perm[i + 1 :])
        a = b = sign
        for row, j in zip(mat, perm):
            c, d = row[j]
            assert c > 0
            a, b = (a * c, b * d) if sign > 0 else (a * d, b * c)
        lo += a
        hi += b
    return [lo, hi]


def reciprocal(mat):
    return [[[S * S // b, S * S // a + 1] for a, b in row] for row in mat]


def minor(mat, n):
    for ri in combinations(range(len(mat)), n):
        for ci in combinations(range(len(mat[0])), n):
            lo, hi = determinant([[mat[i][j] for j in ci] for i in ri])
            if not lo <= 0 <= hi:
                return dict(rows=ri, columns=ci, interval=[lo, hi], terms=factorial(n))
    raise ArithmeticError("uncertified minor")


def controls():
    constant = [[1] * 7 for _ in range(7)]
    a = [[1 + i * j for i in range(7)] for j in range(7)]
    # 1+ij divides a common integer, so clearing denominators preserves rank.
    from math import lcm

    d = lcm(*(v for row in a for v in row))
    b = [[d // x for x in row] for row in a]
    assert all(x * y == d for s, t in zip(a, b) for x, y in zip(s, t))
    return [fox.f.rank(m) for m in (constant, a, b)]


def backtest(old):
    results = []
    for panel in old["models"]:
        h = old["cells"][0]
        delta = panel["alternative"][3]
        other = [x + y for x, y in zip(h, delta)]
        assert sum(h) == sum(other) and min(other) >= 0
        alt = prev.decide(
            old["bg"], [other] + old["cells"][1:], [r[0] for r in old["base"]["cuts"]]
        )
        assert alt["price"] == 2
        values = []
        for row in panel["K"]:
            low, high = [sum(z * r[t ^ (z < 0)] for z, r in zip(delta, row)) for t in (0, 1)]
            values.append(
                [
                    min(abs(low), abs(high)) if low * high > 0 else 0,
                    max(abs(low), abs(high)),
                ]
            )
        r = [max(a for a, b in values) // 2, max(b for a, b in values) // 2 + 1]
        q = panel["noise"][panel["closest"]]
        assert max(q[0], r[0]) <= min(q[1], r[1])
        results.append([h, other, old["base"]["price"], alt["price"], r])
    return results


def run(times, inputs):
    panel = json.loads((inputs / "recovery.json").read_text())
    old = json.loads((ARCHIVE / "clocks.json").read_text())
    inherited = old["models"][0]
    K = inherited["K"]
    records = panel["blocks"]
    observations = [measure(K, q["hist"]) for q in records]
    # The four polynomials have a common factor 1+2z.
    for q in records:
        h = q["hist"]
        assert sum(a * (-1) ** k * 2 ** (3 - k) for k, a in enumerate(h)) == 0
    matrix = list(map(list, zip(*observations)))
    certificates = [
        minor(K, 7),
        minor(reciprocal(K), 7),
        minor(matrix, 3),
        minor(reciprocal(matrix), 4),
    ]
    events = []
    bounds = {}
    for mask, (ids, host, size, _) in enumerate(panel["compatible"], 1):
        active = [i for i in range(4) if mask >> i & 1]
        rad = radius([observations[i] for i in active])
        causes = []
        if len(active) > 1:
            causes.append("histogram")
        for mode, tag in [("separate_prices", "sep"), ("fused_prices", "fused")]:
            for b in range(4):
                p = {records[i][mode][b] for i in active}
                if len(p) > 1:
                    causes.append(f"price/{tag}/{b}")
                if records[host][mode][b] > max(p):
                    causes.append(f"map/{tag}/{b}")
        events.append([mask, ids, host, rad, causes])
        for cause in causes:
            if cause not in bounds or rad[1] < bounds[cause][1][1]:
                bounds[cause] = [mask, rad]
    # A joint interval statement uses both endpoint bounds, including ties.
    for cause, (mask, rad) in bounds.items():
        rad0 = min(v[3][0] for v in events if cause in v[4])
        bounds[cause] = [mask, [rad0, rad[1]]]
    return dict(
        times=inherited["times"],
        K=K,
        scale=S,
        observations=observations,
        events=events,
        first=bounds,
        minors=certificates,
        controls=controls(),
        tails=backtest(old),
    )
