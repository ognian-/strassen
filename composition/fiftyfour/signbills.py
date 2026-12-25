"""Frozen paid sign checks. Include every empty and exhausted cell and reserve discoveries."""

from collections import Counter
from fractions import Fraction
from functools import cache
from math import comb

from ._signs import buckets, loss, sets


@cache
def uniform(opp, same, neutral, s):
    bank = denom = 0
    for i in range(s + 1):
        for j in range(s + 1 - i):
            k = s - i - j
            w = comb(opp, i) * comb(same, j) * comb(neutral, k)
            if 2 * i > s:
                bank += 10 * w * (opp - i - same + j)
            denom += w
    assert denom == comb(opp + same + neutral, s)
    return Fraction(bank, denom)


def audit(price, B, r):
    Z = Counter()
    for (k, z, a, b, buy), X in B:
        n = len(X)
        s = min(r, n) if buy else 0
        T = X[s:]
        flip = bool(s and 2 * X[:s].count(-b) > s)
        changed = -b if flip else b
        Z["coarse"] += sum(loss(a, y, price) for y in X)
        Z["rows"] += n
        Z["reads"] += 2 * n
        Z["signs"] += s
        Z["frozen"] += sum(loss(b, y, price) for y in X) + 2 * n
        Z["serve"] += sum(loss(changed, y, price) for y in T) + 2 * n + 5 * s
        Z["gross"] += sum(loss(b, y, price) - loss(changed, y, price) for y in T)
        Z["net"] += sum(loss(b, y, price) - loss(changed, y, price) for y in T) - 5 * s
        Z["strict"] += (
            sum(loss(a, y, price) - loss(changed, y, price) for y in T) - 2 * n - 5 * s
        )
        if not buy:
            continue
        Z["eligible"] += n
        Z["tails"] += len(T)
        Z["tested_cells"] += 1
        Z["empty_tails"] += int(not T)
        Z["flips"] += int(flip)
        win = 10 * (T.count(-b) - T.count(b))
        Z["oracle"] += max(0, win)
        Z["expected"] += uniform(X.count(-b), X.count(b), X.count(0), s) - 5 * s
        if T:
            event = (
                "success"
                if flip and win > 0
                else "miss"
                if win > 0
                else "loss"
                if flip and win < 0
                else "tie"
                if flip
                else "keep"
            )
            Z[("neg_" if b == -1 else "pos_") + event] += 1
    Z["served_vs_coarse"] = Z["coarse"] - Z["serve"]
    Z["served_vs_frozen"] = Z["frozen"] - Z["serve"]
    assert Z["net"] == Z["gross"] - 5 * Z["signs"] <= Z["oracle"] - 5 * Z["signs"]
    return Z


def record(G):
    v = Counter()
    for j, z in G:
        v.update(z)
    v["expected"] = str(v["expected"])
    H = [(z["net"], j) for j, z in G]
    return {
        "totals": dict(sorted(v.items())),
        "charts": sorted(Counter((s > 0) - (s < 0) for s, j in H).items()),
        "extremes": [min(H), max(H)],
    }


def run(times, inputs):
    S = list(sets(inputs))
    result = []
    examples = []
    for group in ("exchange", "ordered"):
        for iz in range(3):
            M = [(j, T[iz]) for g, j, T in S if g == group]
            for price in (1, 2):
                for mode in ("target", "largest", "all"):
                    P = [(j, buckets(T, price, mode)) for j, T in M]
                    for r in (1, 2, 3):
                        W = [(j, audit(price, B, r)) for j, B in P]
                        result.append([group, iz, price, mode, r, record(W)])
                        if iz == 0 and price == 1 and mode == "target":
                            examples.append(
                                [
                                    group,
                                    r,
                                    [
                                        [
                                            j,
                                            *[
                                                q[k]
                                                for k in (
                                                    "rows",
                                                    "signs",
                                                    "tails",
                                                    "flips",
                                                    "net",
                                                    "strict",
                                                    "served_vs_coarse",
                                                    "served_vs_frozen",
                                                )
                                            ],
                                        ]
                                        for j, q in W
                                        if q["rows"]
                                    ],
                                ]
                            )
    return {"price": result, "target": examples}
