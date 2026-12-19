"""Price a smaller degree-thirteen trade with exact common singleton weights."""

from ..seventeen import schedules as j


def weights(work):
    # Alphabet order is the twelve toggles followed by 5 and 11.
    all_tests = (1 << 14) - 1
    done = j.unions(work)
    suffix = []
    chosen = []
    for i in reversed(range(12)):
        choices = (1 << i) | 0x3000
        prefix = (1 << i) - 1
        tables = []
        for flip in range(2):
            rows = [0] * (1 << 14)
            for m in range(4096):
                rows[m | 1 << (12 + ((m.bit_count() + flip) % 2))] += 1
            for f, count in suffix:
                rows[f] += count
            survivors = j.e.zeta(rows)[::-1]
            for mode in ("nodes", "unit"):
                table = []
                for s in range(prefix, all_tests, 1 << i):
                    fresh = [
                        (1 << (k - i), 1 if mode == "unit" else (work[k] & ~done[s]).bit_count())
                        for k in j.indices(all_tests ^ s)
                    ]
                    n = int(not s & (1 << i)) * (1 if i == 11 else 2 - (s >> 12).bit_count())
                    table.append((survivors[s], n, fresh))
                tables.append(table)

        def wins(w):
            for table in tables:
                dp = [0] * (len(table) + 1)
                for s in reversed(range(1, len(table))):
                    base, n, fresh = table[s]
                    dp[s] = min(dp[s | step] + c * (base + n * w) for step, c in fresh)
                base, n, fresh = table[0]
                costs = [dp[step] + c * (base + n * w) for step, c in fresh]
                if costs[0] >= min(costs[1:]):
                    return False
            return True

        hi = 1
        while not wins(hi):
            hi *= 2
            if hi > 1 << 50:
                raise ArithmeticError("prefix")
        lo = -1
        while hi - lo > 1:
            mid = (hi + lo) // 2
            if wins(mid):
                hi = mid
            else:
                lo = mid
        chosen.append(hi)
        for t in [0] if i == 11 else [4096, 8192]:
            suffix.append(((choices & 4095) | t, hi))
    return chosen[::-1]


def populations(values):
    out = []
    for flip in (0, 1):
        batch = j.trade(j.TOGGLES, flip, 0)
        for q, n in (j.trade(j.TOGGLES, flip, 1) - batch).items():
            (k,) = [i for i in j.TOGGLES if j.p.constraints(q)[i - 1]]
            batch[q] += n * values[j.TOGGLES.index(k)]
        out.append(+batch)
    return out


def run(times, inputs):
    g, roots, _ = j.p.graph()
    _, work, _ = j.t.compile_batch(g, roots, [j.p.point(0, 0, 5)])
    w = weights([work[k - 1] for k in j.TOGGLES + (5, 11)])
    sets = populations(w)
    r = j.price_family(g, roots, j.calibration(), j.TOGGLES, sets)
    return dict(common=w, size=[sum(s.values()) for s in sets], support=list(map(len, sets)), **r)
