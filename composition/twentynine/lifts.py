"""Class-constrained installations and optimal dictionaries at price walls."""

from fractions import Fraction as F
from math import gcd

from .common import old


def run(times, inputs):
    panel = old("paired")
    ref = old("lifts")
    alphabet = panel["masks"]

    def key(ms):
        return sum(1 << alphabet.index(i) for i in set(ms))

    def solve(x, y, rule):
        options = []
        for r in panel["cuts"]:
            k = r["id"][0]
            choices = {}
            for i, (ms, b, ops, ds) in enumerate(r["prices"]):
                if not set(ms) <= set(alphabet):
                    continue
                if (
                    rule
                    and k in rule
                    and any(m.bit_count() % 2 == int(k == "2") for m in ms)
                ):
                    continue
                assert len(ds) == 8 and all(gcd(det, 6) == 1 for det in ds)
                assert b == len(ops) + sum(m.bit_count() for j, c, m, s in ops)
                mask = key(ms)
                choices[mask] = min(choices.get(mask, (10**6,)), (b + y * len(ms), i))
            options.append([(m, *p) for m, p in choices.items()])
        # Keep the entire support until after the prospective extra use.
        # All choices on a cut have the same continuation for a fixed union.
        dp = {0: (0, ())}
        for choices in options:
            nxt = {}
            for m, (v, p) in dp.items():
                for h, c, i in choices:
                    z = m | h
                    val = v + c, p + (i,)
                    if z not in nxt or val < nxt[z]:
                        nxt[z] = val
            dp = nxt
        cost = {m: v + x * m.bit_count() for m, (v, p) in dp.items()}
        best = min(cost.values())
        ties = [m for m in cost if cost[m] == best]
        moves = []
        for i, k in enumerate(alphabet):
            want = 1 << i
            paid, m = min((v + x * (not m & want), m) for m, v in cost.items())
            may = sum(bool(g & want) for g in ties)
            moves.append(
                [
                    k,
                    may,
                    str(paid - best),
                    m,
                    dp[m][1] if 0 < may < len(ties) or m not in ties else [],
                ]
            )
        return dict(
            x=str(x),
            y=str(y),
            rule=rule,
            cost=str(best),
            ties=sorted(ties),
            sample=dp[min(ties)][1],
            moves=moves,
        )

    out = []
    for a, h, price, ids in ref["vertices"]:
        row = solve(F(a), F(h), "")
        assert row["cost"] == price
        assert all(key(ref["witnesses"][i][0]) in row["ties"] for i in ids)
        out.append(row)
    for rule in ("2", "9", "29"):
        for x, y in [(1, F(1, 2)), (1, 1), (2, 0)]:
            out.append(solve(x, y, rule))
    return dict(masks=alphabet, results=out)
