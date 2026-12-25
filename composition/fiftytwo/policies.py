"""Capped exploration and a short public lottery fit on consecutive blocks."""

from ..fortyfive.policies import execution, p, windows
from .common import old


def candidates(times, inputs, starts=range(3952, 4592, 32)):
    ledger = []
    for a in windows.run(times, inputs, starts):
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

    return ledger


def training(ledger):
    from itertools import combinations

    import numpy as np
    from scipy.optimize import linprog

    def regrets(t):
        R = np.array([v for d, k, v in t], dtype=float).transpose(0, 2, 1)
        return (R.max(2, keepdims=True) - R) / np.maximum(
            1, np.ptp(R, axis=2, keepdims=True)
        )

    A = regrets([r for r in ledger if r[1] < 4336])
    B = regrets([r for r in ledger if r[1] >= 4336])

    def groups(g):
        return g.reshape(-1, 16, g.shape[-1]).mean(1)

    M = groups(A)
    W = groups(B)
    Y = B.reshape(-1, B.shape[-1])
    baseline = [float(np.min(w.max(0))) for w in (W, Y)]
    log = []
    for k in (1, 2, 3):
        best = None
        for support in combinations(range(M.shape[1]), k):
            r = linprog(
                [0] * k + [1],
                A_ub=np.c_[M[:, support], -np.ones(len(M))],
                b_ub=np.zeros(len(M)),
                A_eq=[[1] * k + [0]],
                b_eq=[1],
            )
            assert r.success
            row = (float(r.fun), support, r.x[:-1].tolist())
            if best is None or row < best:
                best = row
        value, support, x = best
        assert (
            abs(sum(x) - 1) < 1e-8
            and min(x) >= -1e-8
            and abs((M[:, support] @ x).max() - value) < 1e-8
        )
        log.append(
            [
                k,
                support,
                x,
                value,
                *[float((w[:, support] @ x).max()) for w in (W, Y)],
                [(int(v.argmax()), float(v.max())) for v in B[:, :, support] @ x],
            ]
        )

    # Strict improvement over worst normalized regret one is an exact
    # coverage question. Fit on the raw training rotations only, then
    # measure the frozen support on the same held blocks as above.
    def suffices(G):
        U = G.reshape(-1, G.shape[-1])
        fail = sorted({sum(1 << int(i) for i in np.flatnonzero(row == 1)) for row in U})
        for k in range(1, 16):
            choices = [
                z
                for z in combinations(range(15), k)
                if not any(
                    (w & sum(1 << j for j in z)) == sum(1 << j for j in z) for w in fail
                )
            ]
            if choices:
                return [k, len(choices), choices[0], len(fail)]
        raise AssertionError

    support = suffices(A)

    def uniform(w, z):
        return float(w[:, z].mean(1).max())

    strict = [
        support,
        suffices(B),
        suffices(np.concatenate((A, B))),
        uniform(A.reshape(-1, 15), support[2]),
        uniform(Y, support[2]),
    ]
    fair = [[uniform(W, row[1]), uniform(Y, row[1])] for row in log]
    return [A.shape, B.shape, baseline, log, strict, fair]


def account(held, fee, ceiling, gate):
    seen = []
    trace = []
    last = 15
    for j, (s, stat, date, v, b, *_, z) in enumerate(held):
        ask = j % 3 < 2 and j < 6
        # The monitor knows the charge table. Expose one Boolean only
        # when testing an exploration and keep the price of auditing apart.
        proposal = v + fee * (last != date) + 1 + int(gate == "bit") - min(z)
        explore = ask and (
            gate == "none"
            or (gate == "bit" and proposal <= ceiling)
            or (gate == "history" and all(x[-1] <= ceiling for x in trace))
        )
        exploit = not ask and len(seen) >= 2 and sum(seen[-2:]) > 0
        pick = date if explore or exploit else 15
        c = z[pick - 6]
        if pick != 15 or explore:
            seen.append(b - c)
        actual = c + fee * (last != pick) + int(explore) + int(ask and gate == "bit")
        if explore and gate == "bit":
            assert actual - min(z) <= ceiling
        trace.append([s, explore, pick, b - actual, actual - min(z)])
        last = pick
    bill = sum(r[4] for r in held) - sum(r[-2] for r in trace)
    return [
        fee,
        ceiling,
        gate,
        bill,
        sum(r[1] for r in trace),
        max((r[-1] for r in trace if r[1]), default=0),
        max(r[-1] for r in trace),
        trace,
    ]


def run(times, inputs):
    z = old("policies")
    dates = []
    for stride, held in [
        (11, z["dates"]),
        (17, execution(times, 52000, stride=17)["held"]),
    ]:
        a = []
        for fee in (1, 2):
            r = account(held, fee, None, "none")
            if stride == 11:
                assert r[3] == z["policy"][fee - 1][2]
            a.append(r)
            for lim in (2, 3, 4, 8, 32, 64, 128):
                for gate in ("history", "bit"):
                    a.append(account(held, fee, lim, gate))
        dates.append([stride, sum(q[4] for q in held), held, a])
    return {"dates": dates, "lottery": training(candidates(times, inputs))}
