"""One substitution and one flagged erasure, either order."""

from itertools import product, combinations


def variable(q, count, common, upper=18, distance=3, fixed=0, prefix=False):
    # The first symbol starts at zero. A received prefix must never
    # lie in both radius-one balls, including at the first stop.
    def words(cap, p=(), fee=0):
        if len(p) >= distance:
            yield fee + p[-1], p
        for x in range(q):
            c = fee + 1 + x + abs(x - (p[-1] if p else 0))
            if c + x <= cap:
                yield from words(cap, (*p, x), c)

    for cap in [upper]:
        pool = sorted(words(cap))
        compatible = []
        for i, (fee, w) in enumerate(pool):
            compatible.append(
                sum(
                    1 << j
                    for j, (_, v) in enumerate(pool[:i])
                    if (not common or len(w) == len(v))
                    and sum(x != y for x, y in zip(w, v)) >= distance
                )
            )
        best = None
        joint = None

        def choose(mask, cost, seq):
            nonlocal best, joint
            if len(seq) == count:
                words = [w for f, w in seq]

                def bill(U, d):
                    cells = {}
                    for w in U:
                        cells.setdefault(w[d], set()).add(w[:d])
                    return sum((len(g) + 1) // 2 for g in cells.values())

                def dates(U):
                    return range(1, min(map(len, U)) - 1)

                def pair(U):
                    return min(
                        (bill(U, d) + bill(U, e), d, e)
                        for d in dates(U)
                        for e in range(d + 1, min(map(len, U)))
                    )

                if not joint or cost + 2 < joint[0]:
                    t = pair(words)
                    z = [cost + t[0], t, cost, seq]
                    joint = min(joint, z) if joint else z
                if best and cost + 2 >= best[0]:
                    return
                groups = [
                    [w for w in words if w[0] == x]
                    for x in sorted(set(w[0] for w in words))
                ]

                def insert(slots, U, date):
                    new = slots.copy()
                    for w in U:
                        key = date, w[date]
                        new[key] = new.get(key, set()) | {w[:date]}
                    return new

                # The optional fixed checkpoint is shared by every group.
                # Merge compatible prefix slots at coincident dates.
                def visit(i, slots, ds):
                    nonlocal best
                    bill1 = cost + sum((len(t) + 1) // 2 for t in slots.values())
                    if best and bill1 >= best[0]:
                        return
                    if len({tuple(t[1:]) for t in ds}) > 2:
                        return
                    if i == len(groups):
                        fee = int(len({tuple(t[1:]) for t in ds}) > 1)
                        if best and bill1 + fee >= best[0]:
                            return
                        best = [bill1 + fee, ds, cost, seq]
                        return
                    U = groups[i]
                    if prefix:
                        for d in dates(U):
                            if fixed and ds and d != ds[0][1]:
                                continue
                            parts = {}
                            for w in U:
                                parts.setdefault(w[: d + 1], []).append(w)
                            offers = sorted(parts.items())

                            def second(j, v, decisions):
                                if (
                                    best
                                    and cost
                                    + sum((len(t) + 1) // 2 for t in v.values())
                                    >= best[0]
                                ):
                                    return
                                if j == len(offers):
                                    visit(i + 1, v, ds + [[U[0][0], d, decisions]])
                                    return
                                k, V = offers[j]
                                for e in range(d + 1, min(map(len, V))):
                                    second(j + 1, insert(v, V, e), decisions + [[k, e]])

                            second(0, insert(slots, U, d), [])
                        return
                    for d, e in combinations(range(1, min(map(len, U))), 2):
                        if fixed and ds and (d, e)[fixed - 1] != ds[0][fixed]:
                            continue
                        v = insert(insert(slots, U, d), U, e)
                        visit(i + 1, v, ds + [[U[0][0], d, e]])

                visit(0, {}, [])
                return
            while mask:
                b = 1 << (mask.bit_length() - 1)
                mask -= b
                i = b.bit_length() - 1
                if mask.bit_count() + 1 < count - len(seq):
                    break
                if joint and cost + pool[i][0] + 3 * (count - 1 - len(seq)) >= joint[0]:
                    continue
                choose((mask | b) & compatible[i], cost + pool[i][0], seq + [pool[i]])

        choose((1 << len(pool)) - 1, 0, [])
        if best:
            return [cap, len(pool), best[0], [best[1], joint], best[2], best[3]]
    return upper, len(pool), None, None, None, []


def run(times, inputs):
    out = []
    for q, common in product([3, 4], [True, False]):
        cap, n, price, plan, cost, group = variable(q, 9, common, 15, 4)
        calendar = {x: (d, e) for x, d, e in plan[0]}
        labels = sorted(set(calendar.values()))
        assert len(labels) <= 2
        encoded = [(labels.index(calendar[w[0]]), w[1:]) for _, w in group]
        checks = []
        for (z, w), (v, t) in combinations(encoded, 2):
            # One substitution remains even after an erasure. The
            # branch bit is an independently protected control.
            d = sum(i != j for i, j in zip(w, t))
            assert d >= 3
            checks.append([z == v, d])
        out.append([q, common, price, plan, cost, group, checks])
    return out
