"""Pay for date changes from realized history. Compare all rotations."""

from ..fortyfive.policies import execution, p, windows


def run(times, inputs):
    held = execution(times, 50000, stride=7)["held"]

    def play(period, fee):
        last = 15
        seen = []
        bill = 0
        steps = []
        for j, (seed, stat, date, v, b, *_, z) in enumerate(held):
            explore = j % period < 2
            pick = date if explore or (len(seen) >= 2 and sum(seen[-2:]) > 0) else 15
            cost = z[pick - 6]
            if pick != 15 or explore:
                seen.append(b - cost)
            bill += cost + fee * (pick != last) + int(explore)
            steps.append(
                [
                    seed,
                    pick,
                    b - cost - fee * (pick != last) - int(explore),
                    cost + fee * (pick != last) + int(explore) - min(z),
                ]
            )
            last = pick
        return [period, fee, bill, steps]

    ledger = []
    for a in windows.run(times, inputs, range(3568, 3952, 32)):
        d, k = a["degree"], a["start"]
        menus = p.menu(a)
        prices = {x: (c, h) for x, c, h in a["prices"]}
        hi = a["limit"]
        lo = hi * 3 // 4

        def value(L, change=None, *, hi=hi, lo=lo, prices=prices):
            tick = total = 0
            for i, x in enumerate(L):
                c, h = prices[x]
                tick += c + (i == change)
                if tick >= hi:
                    break
                total += (hi - max(tick, lo)) * h
            return total

        scores = []
        for t in range(512):
            seq = [row[t:] + row[:t] for row in menus]

            scores.append(list(map(value, seq)))
        ledger.append([d, k, list(map(list, zip(*scores)))])

    from fractions import Fraction as F

    scores = {}
    for d in (4, 5):
        seq = [v for j, k, v in ledger if j == d]
        scores[d] = []
        for part in (seq[:8], seq[8:]):
            vals = [min(min(t[i]) for t in part) for i in range(len(seq[0]))]
            scores[d].append(vals)

    def regret(d, i, t):
        vals = scores[d][t]
        return F(max(vals) - vals[i], max(vals) - min(vals) or 1)

    order = sorted(
        range(len(scores[4][0])), key=lambda i: max(regret(d, i, 0) for d in (4, 5))
    )
    return {
        "scores": scores,
        "fit": [
            [i, [[str(regret(d, i, t)) for d in (4, 5)] for t in (0, 1)]] for i in order
        ],
        "policy": [play(3, f) for f in (1, 2)],
        "fixed": sum(r[4] for r in held),
    }
