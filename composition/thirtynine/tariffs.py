"""A change in a preferred cap versus a change in the Pareto set."""

from .common import get
from fractions import Fraction as F


def winner(curve):
    lines = sorted({(2 * a, b, k) for k, _, _, a, b, p in curve})
    out = []
    for a, b, k in lines:
        if any(c < a or c == a and h < k for c, d, h in lines if d == b):
            continue
        lo = max([F(0)] + [F(a - c, d - b) for c, d, h in lines if d > b])
        hi = min([F(2)] + [F(c - a, b - d) for c, d, h in lines if d < b])
        if lo <= hi:
            out.append((lo, hi, a, b, k))
    return out


def run(times, inputs):
    flags = []
    for (p, s, _, A, U), (r, t, _, B, V) in zip(
        get("witness"), get("witness", inputs), strict=True
    ):
        assert (p, s) == (r, t)
        curves = list(map(winner, (A, B)))

        def cap(T, w):
            return min((a + w * b, k) for l0, h, a, b, k in T if l0 <= w <= h)[1]

        cuts = sorted({x for T in curves for q in T for x in q[:2]})
        for i, x in enumerate(cuts):
            for w in [x, (x + cuts[i + 1]) / 2] if i + 1 < len(cuts) else [x]:
                a, b = [cap(T, w) for T in curves]
                if a != b:
                    flags.append([x, w == x, p, s, a, b])
                    break
            else:
                continue
            break
    rates = []
    for root in [False, True]:
        tables = []
        for (r, offset, s), rows in get("angles", inputs):
            if r != root:
                continue
            d = {}
            for (pos, i, L, R, p, q, u, v, x, y, a, b), n in rows:
                t = d.setdefault((pos, i, p, q), [0] * 7)
                for j, flag in enumerate([u, v, x, y, a, b, 1]):
                    t[j] += n * flag
            tables.append(d)
        X, Y = tables
        assert X.keys() == Y.keys() and all(X[i][-1] == Y[i][-1] for i in X)
        rates.append(
            [
                len(X),
                sum(v[-1] for v in X.values()),
                [sum(X[i][j] != Y[i][j] for i in X) for j in range(6)],
            ]
        )
    refit = []
    for seed, moves, _, results, rows in get("steering", inputs):
        costs = []
        for threshold in [0, 8, 16, 24, 32, 40, 48, 64, 100000]:
            bill = sum(
                64 * ((v if n >= threshold else first) - best)
                + (n if n >= threshold else 0)
                + int(0 < threshold < 100000)
                for _, _, n, first, best, v in rows
            )
            costs.append([bill, threshold])
        assert costs[4][0] == results[0][1] and costs[-1][0] == results[1][1]
        refit.append([seed, moves, min(costs), costs])
    return dict(
        flags=[[str(x), *t] for x, *t in sorted(flags)], angles=rates, refit=refit
    )
