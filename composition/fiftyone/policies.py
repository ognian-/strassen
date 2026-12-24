"""Pay for date changes from realized history. Compare all rotations."""

from ..fortyfive.policies import execution, p, windows


def run(times, inputs):
    held = execution(times, 51000, stride=11)["held"]

    def play(period, fee):
        last = 15
        seen = []
        bill = 0
        steps = []
        for j, (seed, stat, date, v, b, *_, z) in enumerate(held):
            explore = j % period < 2 and j < 6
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
    for a in windows.run(times, inputs, range(3952, 4336, 32)):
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

    import numpy as np
    from scipy.optimize import linprog

    # Training constraints include each rotation separately.
    def regrets(rows):
        a = np.array([v for d, k, v in rows], dtype=float).transpose(0, 2, 1)
        return (a.max(2, keepdims=True) - a) / np.maximum(
            1, np.ptp(a, axis=2, keepdims=True)
        )

    a = regrets([r for r in ledger if r[1] < 4208])
    b = regrets([r for r in ledger if r[1] >= 4208])
    h = a.reshape(-1, a.shape[-1])
    fit = linprog(
        [0] * h.shape[1] + [1],
        A_ub=np.c_[h, -np.ones(len(h))],
        b_ub=np.zeros(len(h)),
        A_eq=[[1] * h.shape[1] + [0]],
        b_eq=[1],
    )
    assert fit.success
    q = fit.x[:-1]
    fixed = int(h.max(0).argmin())
    return {
        "weights": q.tolist(),
        "fixed": fixed,
        "train": float((a @ q).max()),
        "held": [
            [
                (d, k),
                float((r @ q).max()),
                float(r[:, fixed].max()),
                float(r[:, 13].max()),
                int((r @ q).argmax()),
            ]
            for r, (d, k, _) in zip(b, [r for r in ledger if r[1] >= 4208])
        ],
        "policy": [play(3, f) for f in (1, 2)],
        "dates": held,
        "baseline": sum(r[4] for r in held),
    }
