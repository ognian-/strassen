"""Join producer windows across two simultaneous stable insertions."""

from ..fortyfive.displacement import b, get, inv, solve, wires


def run(times, inputs):
    name, r, f, k, order, n, returns, *_ = b.get("boxes")["rows"][41]
    raw = b.circuits()[name]
    base = b.schedule(raw, r, f, k)[0]
    peak = get("returns")["peak"]
    pool = {t: w for t, w, *_ in b.shared(base, returns)["trace"]}
    deps = {}
    for j in range(43, 74):
        a, b0, d = raw["ops"][order[j] - 17]
        deps[j] = {
            order.index(x)
            for x in [abs(a), abs(b0) if not d else 0]
            if x > 16 and order.index(x) >= 43
        }
    from .common import get as control

    prior = control("displacement")
    winner = prior["best"][2]
    prices = {}
    saved = {}
    blocked = 0
    overlap = 0

    def trial(arr):
        nonlocal blocked, overlap
        perm = [arr.index(i) for i in range(74)]
        if any(abs(x - i) > 4 for i, x in enumerate(perm)):
            return
        if any(perm[x] > perm[i] for i, g in deps.items() for x in g):
            blocked += 1
            return
        moved = tuple(perm[abs(x) - 17] for t, x in returns)
        fee = inv(perm)
        if moved in saved and saved[moved][0] <= fee:
            return
        if perm[57] in (60, 61) and perm[64] in (60, 61):
            overlap += 1
        saved[moved] = (fee, arr)

    trial(list(range(74)))
    trial(winner)
    # Combine two stable insertions on each side of the join. Keep
    # every dependency before identifying equal read schedules.
    from itertools import product

    for first in (winner, list(range(74))):
        for i, j in product(range(54, 58), range(64, 68)):
            for a, b0 in product(range(i, i + 5), range(j - 4, j + 1)):
                if a == b0:
                    continue
                h = [x for x in first if x not in (i, j)]
                for k, v in sorted([(a, i), (b0, j)]):
                    h.insert(k, v)
                trial(h)
    for moved, (fee, arr) in saved.items():
        new = []
        ids = dict(enumerate(range(17)))
        for x, (_, v) in zip(moved, returns):
            new.append(
                [max(new[-1][0] if new else 0, x + 1), (17 + x) * (1 if v > 0 else -1)]
            )

        def read(x):
            return ids[abs(x)] * (1 if x >= 0 else -1)

        ops = []
        for i in arr:
            a, v, d = raw["ops"][order[i] - 17]
            ops.append([read(a), v if d else read(v), d])
            ids[order[i]] = len(ops) + 16
        outs = list(map(read, raw["outputs"]))
        seq = wires(dict(ops=ops, outputs=outs))
        assert outs == [x for _, x in new] and seq == [base[i] for i in arr]
        assert pool == {t: w for t, w, *_ in b.shared(seq, new)["trace"]}
        z = solve(new, pool, peak)
        if z:
            bill, path, _ = z
            if fee not in prices or bill < prices[fee]:
                prices[fee] = bill
    from fractions import Fraction as F

    def envelope(H):
        rows = []
        for i, bill in sorted(H.items()):
            lo = max([F(0)] + [F(bill - x, k - i) for k, x in H.items() if k > i])
            hi = min((F(x - bill, i - k) for k, x in H.items() if k < i), default=None)
            if hi is None or lo <= hi:
                rows.append([i, bill, str(lo), str(hi)])
        return rows

    old = {0: prices[0]}
    for f, v in prior["prices"]:
        old[f] = min(old.get(f, v), v)
    return dict(
        blocked=blocked,
        overlap=overlap,
        prices=sorted(prices.items()),
        trials=len(saved),
        earlier=envelope(old),
        mixed=envelope(prices | {i: min(x, prices.get(i, x)) for i, x in old.items()}),
    )
