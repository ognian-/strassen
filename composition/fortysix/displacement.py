"""Third displacement with actual dependencies and stable extension."""

from functools import cache
from itertools import combinations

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
    assert all(j - max(g) > 6 for j, g in deps.items() if j >= 48 and g)

    @cache
    def count(mask):
        i = 43 + mask.bit_count()
        if i == 74:
            return 1
        return sum(
            count(mask | 1 << j)
            for j in range(max(43, i - 3), min(74, i + 4))
            if not mask >> j & 1
            and all(mask >> x & 1 for x in deps[j])
            and (i < 46 or j == i - 3 or mask >> (i - 3) & 1)
        )

    first = []
    for p in combinations(range(51, 61), 4):
        others = iter(sorted(set(range(51, 61)) - set(p)))
        perm = [p[j - 54] if 54 <= j < 58 else next(others) for j in range(51, 61)]
        if all(abs(t - j) <= 3 for j, t in enumerate(perm, 51)):
            first.append((p, inv(perm)))
    classes = {}
    total = 0

    def extend(L):
        nonlocal total
        j = len(L) + 64
        if j < 74:
            for t in range(j - 3, min(74, j + 4)):
                if t not in L:
                    extend(L + (t,))
            return
        prefix = sorted(set(range(61, 74)) - set(L))
        if max(prefix) > 66 or any(abs(x - i) > 3 for i, x in enumerate(prefix, 61)):
            return
        total += 1
        fee = inv(prefix + list(L))
        dates = []
        members = []
        for i, x in enumerate(L):
            if not dates or x + 1 > dates[-1]:
                dates.append(x + 1)
                members.append([])
            members[-1].append(x + 9)
            if i == 3:
                h = len(dates) - 1
        if fee + 15 > 111:
            return

        # The four reads all occur at dates[h]. Compute their
        # expiration classes before choosing hardware retention.
        def profile(x):
            return sum(t > x for t in dates)

        key = tuple(tuple(sorted(map(profile, g))) for g in members)
        v = classes.setdefault((tuple(dates), h, key), (fee, L))
        if (fee, L) < v:
            classes[tuple(dates), h, key] = fee, L

    extend(())
    finalists = {}
    for (dates, h, K), (fee, L) in classes.items():
        for mid, d in first:
            groups = list(K)
            groups[h] = tuple(
                sorted((*K[h], *(sum(t > x + 9 for t in dates) for x in mid)))
            )
            charge = 1
            for i, g in enumerate(groups):
                past = len(dates) - i
                charge += 2 * sum(u >= past for u in g)
                charge += int(i + 1 < len(groups) and min(g) >= past - 1) - int(
                    min(g) >= past
                )
            if fee + d + 15 * charge > 111:
                continue
            key = tuple(groups)
            row = (fee + d, (48, 49) + L[:4] + mid + L[4:])
            if row < finalists.get(key, (9999,)):
                finalists[key] = row
    best = (9999,)
    rows = []
    for fee, moved in sorted(finalists.values()):
        new = []
        ids = dict(enumerate(range(17)))
        for x, (_, v) in zip(moved, returns):
            new.append(
                [max(new[-1][0] if new else 0, x + 1), (17 + x) * (1 if v > 0 else -1)]
            )
        pos = dict(zip([abs(x) - 17 for t, x in returns], moved))
        other = iter(sorted(set(range(74)) - set(moved)))
        perm = [pos[i] if i in pos else next(other) for i in range(74)]
        assert inv(perm) == fee and max(abs(x - i) for i, x in enumerate(perm)) <= 3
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
        late=total,
        middle=len(first),
        filtered=len(finalists),
        classes=len(classes),
        prices=rows,
        best=best,
    )
