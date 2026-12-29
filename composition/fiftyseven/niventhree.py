"""Prefix arity under every kind of damage counted by a Hamming budget."""

from .nivenjoint import finish_table
from .nivenwalk import GOALS, deadlines, optimal


def predict(h, e):
    s = h // 2
    r = h - s
    T = 6 * h - 3
    a, b, c = (2, 3, 4) if not e else (e + 3, e + 3, e + 4)
    point = r * (a + b) + s * c
    U = 6 * ((s - 1) // 2) + (4 if s % 2 == 0 else 0)
    return (
        T,
        [point, 2 * h * c, point + h * c],
        [6 * s - 2, 4 * h - 2 - 2 * int(h == 3), 6 * s - 2, U],
    )


def full(h, e):
    T, costs, forecast = predict(h, e)
    l = h - 1
    cells, F = optimal(e, l, T)
    latest = deadlines(e, l, cells, T)
    assert [v[-1][1] for v in F.values()] == costs, (h, e, F)
    assert max(v[-1][0] for v in F.values()) == T
    assert [t for J, t, w in latest] == forecast, (h, e, latest)
    compulsory = forecast[-1] + 1
    offers = {}
    for g, cost in zip(GOALS.values(), costs, strict=True):
        back = finish_table(cells, e, T, l, g)
        for v in (compulsory - 1, compulsory):
            for state, (bill, k, prefix) in cells[v].items():
                if state in back[v]:
                    due, suffix = back[v][state]
                    offers.setdefault((v, prefix), []).append(
                        (bill + due - cost, suffix)
                    )
    best = []
    for t in (compulsory - 1, compulsory):
        offers_at_t = {}
        for (v, w), bills in offers.items():
            if v == t and len(bills) == 3:
                change = tuple(x for x, _ in bills)
                val = (max(change), sum(change), change, w, [p for _, p in bills])
                letter = w[-1] if w else 0
                offers_at_t[letter] = min(val, offers_at_t.get(letter, val))
        best.append(min(offers_at_t.values()))
    assert [b[0] for b in best] == [0, 1]
    return [h, e, T, costs, latest, best]


def by_counts(h):
    # Work directly with the numbers of U and Q dates in a prefix.
    s, r = h // 2, (h + 1) // 2
    T, _, answer = predict(h, 0)
    plans = [(2 * r, s, 0), (0, h, h), (2 * r, s, h)]
    observed = []
    for clients in ((0, 1), (0, 2), (1, 2), (0, 1, 2)):

        def possible(n, clients=clients):
            # For each type take its maximum shared demand. Each client
            # has the same inventory of remaining dates after this prefix.
            v = (n + 1) // 3
            u = n - v
            a, b, d = (min(plans[i][j] for i in clients) for j in range(3))
            used = min(u, a), min(v, b)
            f = min(d, n - sum(used))
            return all(
                plans[i][0] - used[0] <= 2 * h - 1 - u
                and plans[i][1] - used[1] <= h - v
                and sum(plans[i]) - sum(used) - f <= 3 * h - 1 - n
                for i in clients
            )

        lo, hi = 0, 3 * h - 1
        assert possible(lo) and not possible(hi)
        while hi - lo > 1:
            m = (lo + hi) // 2
            if possible(m):
                lo = m
            else:
                hi = m
        observed.append(2 * lo)
    assert observed == answer
    return [h, T, observed]


def run(times, inputs):
    return {
        "explicit": [full(h, e) for h in range(2, 7) for e in (0, 1, 5)],
        "counts": [by_counts(h) for h in (*range(2, 65), 127, 128, 10**6, 10**9 + 1)],
    }
