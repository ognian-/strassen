"""Pay for date changes from realized history. Compare all rotations."""

from ..fortyfive.policies import execution, p, windows


def run(times, inputs):
    held = execution(times, 47000)["held"]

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
            steps.append([seed, pick, b - cost])
            last = pick
        return [period, fee, bill, steps]

    ledger = []
    for a in windows.run(times, inputs, range(3312, 3568, 32)):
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
    choices = []
    for d in sorted({x[0] for x in ledger}):
        rows = [x for x in ledger if x[0] == d]
        for func in (min, sum):
            i = max(
                range(len(rows[0][2])),
                key=lambda j: func(x for _, _, L in rows[:4] for x in L[j]),
            )
            choices.append(
                [
                    d,
                    func.__name__,
                    i,
                    [
                        [k, sum(L[i]), min(L[i]), max(map(sum, L))]
                        for _, k, L in rows[4:]
                    ],
                ]
            )
    return {
        "choices": choices,
        "policy": [play(p, f) for p in (3, 4, 6, 8) for f in (1, 2)],
        "fixed": sum(r[4] for r in held),
    }
