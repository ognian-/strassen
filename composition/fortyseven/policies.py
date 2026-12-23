"""Pay for date changes from realized history. Compare all rotations."""

from ..fortyfive.policies import execution, p, windows
from .common import past


def run(times, inputs):
    held = execution(times, 47000)["held"]

    def play(rows, fee):
        last = 6
        bill = 0
        gain = 1
        log = []
        for seed, stat, date, v, b, *_, z in rows:
            # Stay with the installed date if the last saving was zero.
            pick = last if not gain else (date if gain > 0 else 15)
            cost = z[pick - 6]
            gain = b - cost
            bill += cost + fee * (pick != last) + 1
            log.append([seed, pick, cost, b, gain])
            last = pick
        return [fee, bill, log]

    ledger = []
    for a in windows.run(times, inputs, range(3312, 3440, 32)):
        d, k, q, *_ = next(
            t
            for t in past(45, "policies")["ledger"]
            if t[:2] == [a["degree"], a["start"]]
        )
        menus = p.menu(a)
        prices = {x: (c, h) for x, c, h in a["prices"]}
        hi = a["limit"]
        lo = hi * 3 // 4

        def value(L, change=None):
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
            i, j, n = q[:3]
            head = seq[i][:n]
            used = set(head)
            change = (
                i != j
                and n < 512
                and (
                    len(q) == 3
                    or (sum(prices[x][1] for x in head) <= q[3]) == bool(q[4])
                )
            )
            fixed = list(map(value, seq))
            scores.append(
                fixed
                + [
                    value(head + [x for x in seq[j] if x not in used], n)
                    if change
                    else fixed[i]
                ]
            )
        columns = list(zip(*scores))
        best = max(range(len(menus)), key=lambda i: sum(columns[i]))
        ledger.append(
            [
                d,
                k,
                q,
                best,
                [sum(c) for c in columns],
                [x - y for x, y in zip(columns[best], columns[-1])],
            ]
        )
    return dict(
        rows=[play(held, f) for f in [1, 2]],
        fixed=sum(r[4] for r in held),
        ledger=ledger,
    )
