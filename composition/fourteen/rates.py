"""Log wire rates by optimizing tilted polynomial masses, plus exact finite controls."""

import json
from fractions import Fraction as Q
from math import log2, sqrt

from ..wire_powers import costs, power


def evaluate(p, t):
    v = 0
    for a in reversed(p):
        v = v * t + a
    return v


def roots(p):
    # The derivative partitions [0,1] into monotone intervals. Only
    # sign-changing roots are needed in the maximization.
    while len(p) > 1 and p[-1] == 0:
        p = p[:-1]
    if len(p) < 2:
        return []
    if len(p) == 2:
        t = -p[0] / p[1]
        return [t] if 0 < t < 1 else []
    cuts = [0, *roots([j * a for j, a in enumerate(p)][1:]), 1]
    out = []
    for a, b in zip(cuts, cuts[1:]):
        x = evaluate(p, a)
        if not x and a:
            out.append(a)
        if x * evaluate(p, b) >= 0:
            continue
        for _ in range(60):
            mid = (a + b) / 2
            if (evaluate(p, mid) > 0) == (x > 0):
                a = mid
            else:
                b = mid
        out.append((a + b) / 2)
    return out


def rate(p, q, alpha):
    # log2(q(t)/p(t)) + alpha log2 t
    if not alpha:
        return (log2(q[0] / p[0]), 0, [])
    beta = Q(alpha)
    deriv = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            deriv[i + j] += (beta.numerator + beta.denominator * (j - i)) * x * y
    candidates = roots(deriv)

    def value(t):
        return log2(evaluate(q, t) / evaluate(p, t)) + float(beta) * log2(t)

    best = max([1, *candidates], key=value)
    return value(best), best, candidates


def run(times, inputs):
    z = json.loads((inputs / "wires.json").read_text())
    rows = [("full", [1, 25, 10], [1, 80, 125, 10])]
    rows.extend((str(r["packet"][1]), r["zero"], r["packet"]) for r in z["balanced"])
    out = {}
    for name, d, a in rows:
        finite = []
        for n in (1, 2, 10, 40, 120, 240):
            g = power(d, n)
            f = power(a, n)
            target = power([36, 180], n)
            finite.append(dict(n=n, values=[costs(g, f, target, b) for b in range(2 * n + 1)]))
        curve = []
        alphas = sorted(
            {Q(i, 100) for i in range(201)} | {Q(5, 6), *(Q(i, 10000) for i in range(6870, 6941))}
        )
        for alpha in alphas:
            sep = rate(d, [36], alpha)
            fused = rate(a, [36, 180], alpha)
            if sep[0] + 1e-10 < fused[0]:
                raise ArithmeticError("fusion inequality")
            curve.append([str(alpha), *sep[:2], *fused[:2], len(fused[2])])
        out[name] = dict(curve=curve, finite=finite)
    if abs(rate(rows[0][1], [36], 1)[0] - log2(36 / (25 + 2 * sqrt(10)))) > 1e-12:
        raise ArithmeticError("central control")
    return out
