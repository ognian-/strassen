"""One substitution and one flagged erasure, either order."""

from itertools import product, combinations


def variable(q, count, common, upper=18, distance=3):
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

                for d in range(1, min(map(len, words)) - 1):
                    f = bill(words, d)
                    if joint and cost + f + 1 >= joint[0]:
                        continue
                    fixed = min(
                        (bill(words, j), j) for j in range(d + 1, min(map(len, words)))
                    )
                    t = [cost + f + fixed[0], d, fixed, cost, seq]
                    if joint is None or t < joint:
                        joint = t
                    if best and cost + f + 1 >= best[0]:
                        continue
                    # After the first emission the actual prefix determines
                    # the next checkpoint. Sharing remains local to a date.
                    groups = sorted(set(w[: d + 1] for w in words))
                    offers = []
                    for p in groups:
                        g = [w for w in words if w[: d + 1] == p]
                        offers.append(
                            [
                                (j, [(w[:j], w[j]) for w in g])
                                for j in range(d + 1, min(map(len, g)))
                            ]
                        )
                    rec = [fixed[0], [fixed[1]] * len(groups)]

                    def visit(i, dates, slots):
                        b = sum((len(v) + 1) // 2 for v in slots.values())
                        if b >= rec[0]:
                            return
                        if i == len(groups):
                            rec[:] = [b, dates]
                            return
                        for j, parts in offers[i]:
                            z = slots.copy()
                            for pref, x in parts:
                                z[j, x] = z.get((j, x), set()) | {pref}
                            visit(i + 1, dates + [j], z)

                    visit(0, [], {})
                    offer = [cost + f + rec[0], [d, rec[1], f, fixed], cost, seq]
                    if best is None or offer < best:
                        best = offer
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
    raise ValueError(q)


def run(times, inputs):
    result = []
    for q, common in product([2, 3, 4], [False, True]):
        cap, n, total, d, cost, group = variable(q, 8, common, 15, 4)
        checks = 0
        for (_, w), (_, v) in combinations(group, 2):
            for lost in range(-1, min(len(w), len(v))):
                assert (
                    sum(x != y for j, (x, y) in enumerate(zip(w, v)) if j != lost) >= 3
                )
                checks += 1
        result.append([q, common, cap, n, total, d, cost, group, checks])
    return result
