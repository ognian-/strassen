"""Two consecutive withdrawals on physical prefixes and the eighth payment."""

from itertools import combinations, product

from ..fortyseven.common import past
from ..sixtytwo.choicesdates import family
from ._write import emit


def cover(W, protected=0):
    full = (1 << 64) - 1
    costs = [(protected, 0)]
    for m in set(W):
        costs.extend([(K | m, n + 1) for K, n in costs[:]])
    return min(n + (full ^ K).bit_count() for K, n in costs)


def booking():
    old = past(61, "choicesexpiry")["paid"]["original"]
    masks = [v for v, t in old]
    arcs, _ = family()
    paths = {}
    rows = {i: {} for i in range(42, 46)}
    for a, h, m, *prev in arcs[::-1]:
        if not h:
            paths[a] = [(j,) for j in prev if j <= 45]
            for t, dates in rows.items():
                if m.bit_count() > 0 and any(j >= t for j in prev):
                    dates[t,] = m | dates.get((t,), 0)
        elif m.bit_count() > 1:
            paths[a] = [w + (a,) for b in prev for w in paths[b] if w[0] + h <= 45]
            for w in paths[a]:
                t = w[0] + h
                if t in rows:
                    rows[t][w] = m

    def saved(t):
        R = rows[t]
        return sorted([w for w in R if R[w].bit_count() > 1], key=lambda w: (R[w], w))

    def offers(t):
        return [
            masks.index(v)
            for j, v, n in past(62, "choicesdates")["counts"]
            if j == t
            for _ in range(n)
        ]

    base = offers(42)
    result_rows = []
    for t in (42, 43, 44):
        U, V = offers(t), offers(t + 1)
        links = [[i for i, a in enumerate(U) if masks[b] & ~masks[a] == 0] for b in V]
        cases = list(product(*links))
        assert U == [masks.index(rows[t][w]) for w in saved(t)]
        assert V == [masks.index(rows[t + 1][w]) for w in saved(t + 1)]
        physical = tuple(
            saved(t).index(w[:-1] if len(w) > 1 else (t,)) for w in saved(t + 1)
        )
        assert physical in cases
        result = []
        for k in range(len(base) + 1):
            for held in combinations(base, k):
                earliest = k + cover([masks[i] for i in U], sumset(held, masks))
                prices = []
                for parent in cases:
                    trial = []
                    for f in range(len(U)):
                        at1 = k + cover(
                            [masks[i] for j, i in enumerate(U) if j != f],
                            sumset(held, masks),
                        )
                        for g in range(len(V)) if any(a != f for a in parent) else [-1]:
                            if g >= 0 and parent[g] == f:
                                continue
                            at2 = k + cover(
                                [
                                    masks[i]
                                    for j, i in enumerate(V)
                                    if j != g and parent[j] != f
                                ],
                                sumset(held, masks),
                            )
                            trial.append((max(at1, at2), at1, at2, f, g))
                    prices.append(max(trial))
                result.append(
                    [
                        held,
                        earliest,
                        min(prices),
                        max(prices),
                        prices[cases.index(physical)],
                    ]
                )
        result_rows.append([t, U, V, links, len(cases), physical, result])
    return result_rows


def sumset(held, masks):
    z = 0
    for j in held:
        z |= masks[j]
    return z


def crossing():
    D = past(62, "choicesshare")
    result_rows = []
    for A in D["arcs"]:
        S = {1}
        record = []
        chosen = 1
        for t in range(1, 10):
            events = [(u, k, i, j, b, v, f) for u, k, i, j, b, v, f in A if u in S]
            assert events and 0 not in S
            if t <= 7:
                action, _ = D["longest"][t - 1]
                chosen = next(
                    v
                    for u, k, i, j, b, v, f in events
                    if u == chosen and [k, i, j, b] == action
                )
            record.append(
                [
                    len(S),
                    len(events),
                    sorted({j for u, k, i, j, b, v, f in events}),
                    sorted({k for u, k, i, j, b, v, f in events}),
                ]
            )
            S = {v for u, k, i, j, b, v, f in events}
        result_rows.append(record)
    assert result_rows[0][7][2] == [773907] and result_rows[1][7][2] == [772635]
    return result_rows


def run():
    data = booking()
    print(
        [
            (t, n, [(h, u[0], v[0]) for h, j, u, v, p in r])
            for t, a, b, k, n, _, r in data
        ],
        flush=True,
    )
    return {"bookings": data, "eighth": crossing()}


if __name__ == "__main__":
    emit(run)
