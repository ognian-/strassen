"""Worst quote regret if a worker sequence can stop after any sale."""

from itertools import accumulate, combinations

from .quotes import COST, LENGTHS, MENUS, choose, risk, values


def profile(V, budget):
    perfect = [
        sum(sorted([max(0, g - COST) for g in V[:i]], reverse=True)[:budget])
        for i in range(1, len(V) + 1)
    ]
    rows = []
    for k in range(min(budget, len(V)) + 1):
        for S in combinations(range(len(V)), k):
            gain = list(accumulate(x - COST if i in S else 0 for i, x in enumerate(V)))
            loss = [target - z for target, z in zip(perfect, gain, strict=True)]
            assert min(loss) >= 0
            rows.append([max(loss), loss[-1], list(S), loss])
    best = min(rows)
    terminal = min(rows, key=lambda t: (t[1], t[0], t[2]))
    return {"known": perfect, "terminal": terminal.copy(), "arbitrary": best}


def run(times, inputs):
    # Only public compatibility and length enter the robust schedule.
    V = []
    picks = []
    for menu in MENUS:
        for n in LENGTHS:
            avail = menu[0] is not None
            x, a = min((risk(n, avail, c), c) for c in range(3) if c != 1 or avail)
            V.append(x)
            picks.append(a)
    out = []
    for k in range(len(V) + 1):
        z = profile(V, k)
        for tag in ("terminal", "arbitrary"):
            *_, reads, _ = z[tag]
            bills = []
            actions = []
            for i, a in enumerate(picks):
                n = LENGTHS[i % 3]
                offer = MENUS[i // 3]
                v = values(n, offer)
                b = choose(n, offer) if i in reads else a
                bills.append(max(v) - v[b] + COST * int(i in reads))
                actions.append(b)
            worst = sum(V) - z["known"][-1] + z[tag][1]
            assert sum(bills) <= worst
            z[tag] += [actions, sum(bills), worst]
        out.append(z)
    return {"risk": V, "blind": picks, "budget": out}
