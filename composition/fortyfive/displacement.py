"""Displacement two, with stable extension of prescribed read positions."""

from functools import cache

from ..fortythree.returns import b, get, solve
from ..twentyseven.boxes import wires


def inv(g):
    return sum(a > b for j, a in enumerate(g) for b in g[j + 1 :])


def layouts(start, n):
    # Sort inactive producers. Two crossing inactive producers can
    # exchange positions without increasing the displacement bound.
    def rec(g, remaining):
        if not remaining:
            filled = iter(sorted(set(range(start - 2, start + n + 2)) - set(g)))
            h = [*map(lambda _: next(filled), range(2)), *g, *filled]
            if max(abs(x - i) for i, x in enumerate(h, start - 2)) <= 2:
                yield g, inv(h)
            return
        i = start + len(g)
        for t in range(i - 2, min(74, i + 3)):
            if t not in g:
                yield from rec(g + (t,), remaining - 1)

    return list(rec((), n))


def run(times, inputs):
    name, r, f, k, order, n, returns, *_ = b.get("boxes")["rows"][41]
    raw = b.circuits()[name]
    base = b.schedule(raw, r, f, k)[0]
    peak = get("returns")["peak"]
    pool = {t: w for t, w, *_ in b.shared(base, returns)["trace"]}
    assert all(peak - w == 2 for t, w in pool.items() if t >= 50)
    assert [abs(x) - 17 for t, x in returns] == [
        48,
        49,
        64,
        65,
        66,
        67,
        54,
        55,
        56,
        57,
        68,
        69,
        70,
        71,
        72,
        73,
    ]
    deps = {}
    for j in range(43, 74):
        a, b0, d = raw["ops"][order[j] - 17]
        deps[j] = {
            order.index(x)
            for x in [abs(a), abs(b0) if not d else 0]
            if x > 16 and order.index(x) >= 43
        }
    assert all(j - max(g) >= 4 for j, g in deps.items() if g and j >= 52)

    @cache
    def count(used):
        i = 43 + used.bit_count()
        if i == 74:
            return 1
        return sum(
            count(used | 1 << (j - 43))
            for j in range(max(i - 2, 43), min(i + 3, 74))
            if not used >> (j - 43) & 1
            and all(used >> (v - 43) & 1 for v in deps[j])
            and (i < 45 or j == i - 2 or used >> (i - 45) & 1)
        )

    first = layouts(54, 4)
    last = layouts(64, 10)
    # First two read times are irrelevant to later bills. They cannot incur
    # a reload there and their two expirations precede every subsequent read.
    classes = {}
    passed = 0
    for late, c in last:
        for middle, d in first:
            # At a read, two spare slots and one scratch for a reload
            # leave at most one retained item of an expired coefficient.
            moved = (48, 49) + late[:4] + middle + late[4:]
            groups = {}
            now = 0
            for x in moved:
                now = max(now, x + 1)
                groups.setdefault(now, []).append(x + 9)
            dates = list(groups)
            charge = 0
            for j, (t, g) in enumerate(groups.items()):
                cost = sum(u < t for u in g)
                charge += 2 * cost
                if j + 1 < len(dates) and max(g) < dates[j + 1]:
                    charge += 1 - (max(g) < t)
                elif j + 1 == len(dates):
                    charge -= int(max(g) < t)
            if 15 * charge + c + d > 111:
                continue
            passed += 1
            key = tuple(
                tuple(sorted(sum(t > u for t in dates) for u in g))
                for g in groups.values()
            )
            classes[key] = min(classes.get(key, (999,)), (c + d, moved))
    best = (1111,)
    rows = []
    for fee, moved in sorted(classes.values()):
        new = []
        ids = dict(enumerate(range(17)))
        for x, (_, v) in zip(moved, returns):
            new.append(
                [max(new[-1][0] if new else 0, x + 1), (17 + x) * (1 if v > 0 else -1)]
            )
        pos = dict(zip([abs(x) - 17 for t, x in returns], moved))
        other = iter(sorted(set(range(74)) - set(moved)))
        perm = [pos[i] if i in pos else next(other) for i in range(74)]
        assert inv(perm) == fee and max(abs(x - i) for i, x in enumerate(perm)) <= 2
        arr = sorted(range(74), key=perm.__getitem__)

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
            rows.append([fee, bill])
            best = min(best, (fee + bill, bill, arr, new, path))
    assert best[0] <= 111
    return dict(
        total=count(0),
        layouts=[len(first), len(last)],
        passed=passed,
        classes=len(classes),
        prices=rows,
        best=best,
    )
