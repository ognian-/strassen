"""Choose which forced row bears the gain. Compare both derivative budgets."""

from itertools import combinations, pairwise

from gmpy2 import mpq as Q

from ..fortyseven.common import get
from ._takeover import bank, coefficient, decimal, order, upper, vertices


def curve(r, k=4, policy="plus", physical=False):
    K, A, _ = bank()
    C = -K[8][0]
    f = A[r]
    V = vertices(k)
    W = []
    for u in V:
        m, b = coefficient(f, u, k)
        n = Q(max(u[2] - u[1], 0) * C, order(u, k))
        x = {"plus": m, "minus": n, "both": m + n}[policy]
        W.append((x * Q(abs(f[1] - f[2]), C) if physical else x, b))
    return [(t, i, *W[i]) for t, i in upper(W)]


def at(C, t):
    _, i, m, b = next(v for v in reversed(C) if v[0] <= t)
    return m * t + b, i, m, b


def compare(C, D):
    cuts = sorted({t for t, *_ in C + D})
    more = []
    for i, t in enumerate(cuts):
        _, _, a, b = at(C, t)
        _, _, c, d = at(D, t)
        if a != c:
            w = (d - b) / (a - c)
            if t < w and (i + 1 == len(cuts) or w < cuts[i + 1]):
                more.append(w)
    T = sorted(cuts + more)

    def sign(t):
        h = at(D, t)[0] - at(C, t)[0]
        return int(h > 0) - int(h < 0)

    intervals = [sign((x + y) / 2) for x, y in pairwise(T)] + [sign(T[-1] + 1)]
    switches = []
    for j, t in enumerate(T):
        before = intervals[j - 1] if j else None
        after = intervals[j]
        here = sign(t)
        if before == after == here:
            continue
        switches.append([decimal(t), before, here, after, at(C, t)[1], at(D, t)[1]])
    return switches


def run(times, inputs):
    panel = get("gainbanks", inputs)
    out = {}
    R = [15, 23, 26, 35]
    for physical, label in [(False, "normalized"), (True, "physical")]:
        C = {r: curve(r, physical=physical) for r in R}
        out[label] = [[a, b, compare(C[a], C[b])] for a, b in combinations(R, 2)]
    controls = []
    for k in (1, 4):
        for r in R:
            C, D, U = [curve(r, k, p) for p in ("plus", "minus", "both")]
            # Independent pointwise identity for the two possible
            # readings away from, and at, both lists of transitions.
            T = sorted({t for t, *_ in C + D + U})
            for t in T + [T[-1] + 1]:
                assert at(U, t)[0] == max(at(C, t)[0], at(D, t)[0])
            controls.append([k, r, compare(C, D), [[decimal(t), i] for t, i, *_ in U]])
    out["controls"] = controls
    ages = []
    for group in panel["prices"]:
        p = Q(group["price"])
        for r, u, _n in group["pairs"]:
            a, b = r
            g1, g2 = [
                Q(next(v["binding"] for v in group["upgrades"] if v["row"] == i))
                for i in r
            ]
            # At exact equality the better performer still attains p.
            assert g1 != g2
            ages.append(
                [
                    group["level"],
                    r,
                    u,
                    decimal(min(g1, g2)),
                    decimal(max(g1, g2)),
                    a if g1 > g2 else b,
                ]
            )
            for i in r:
                C = curve(i)
                t = Q(1) / p
                # All contacts on the raw ray occur with gain > 1.
                assert all(1 / (p * at(C, h)[0]) > 1 for h, *_ in C)
                m, b = C[-1][-2:]
                assert m > 0 and (t - b) / m > C[-1][0] and C[-1][1] == 55
    out["ages"] = ages
    return out
