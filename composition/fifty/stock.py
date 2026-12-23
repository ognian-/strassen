"""One more exact join at first failed read, delaying both inverse operations."""

from collections import Counter

from ..fortythree import stock


def run(times, inputs):
    log = Counter()
    examples = []
    s = stock.s

    def visit(seq, k, bank, near):
        start = set(bank.live)
        for a, b in seq[:k]:
            start.difference_update(a)
            start.update(b)
        protected = bank.sealed | {bank.G, bank.Z}

        def choices(live, avoid):
            from itertools import combinations

            for x, y in combinations(sorted(live - protected - avoid), 2):
                yield from s.joins(x, y)

        def overflow(live):
            return len(live) - len(set(map(s.column, live)))

        from functools import cache

        @cache
        def alternatives(q):
            mid = q[1][0]
            p = s.prior
            result = [q[0]]
            for i in range(3):
                for y in sorted(near[mid[i]]):
                    z = p.old.sub(mid[i], y)
                    if y >= z:
                        continue
                    a = p.split(
                        (mid, p.old.replace(mid, i, y), p.old.replace(mid, i, z))
                    )[1]
                    if set(a) != set(q[0]) and not set(a) & protected:
                        result.append(a)
            return result

        def replay(live, i, debts, done, ops, peak, delay):
            if i == len(seq) and not debts:
                log["win"] += 1
                if len(examples) < 2:
                    examples.append([peak, delay, ops])
                return
            if i < len(seq):
                a, b = map(set, seq[i])
                if a <= live and not b & (live - a):
                    after = (live - a) | b
                    if not overflow(after):
                        replay(after, i + 1, debts, done, ops, peak, delay + len(debts))
                        return
                if not done and a - live:
                    log["miss"] += 1
                    for join in choices(live, a | {q[1][0] for q in debts}):
                        after = (live - set(join[0])) | set(join[1])
                        if len(after) != len(live) - 1 or overflow(after):
                            continue
                        log["second"] += 1
                        replay(
                            after,
                            i,
                            debts + [join],
                            True,
                            ops + [[i, join]],
                            peak,
                            delay,
                        )
            for q in debts:
                if not set(q[1]) <= live:
                    continue
                for pair in (
                    alternatives(tuple(map(tuple, q)))
                    if done and q == ops[1][1]
                    else [q[0]]
                ):
                    log["different"] += int(set(pair) != set(q[0]))
                    after = (live - set(q[1])) | set(pair)
                    h = overflow(after)
                    if h <= 1 and len(after) == len(live) + 1:
                        log["undo" + str(h)] += 1
                        replay(
                            after,
                            i,
                            [r for r in debts if r != q],
                            done,
                            ops + [[i, [q[1], pair]]],
                            max(peak, h),
                            delay,
                        )

        for join in choices(start, set(seq[k][0])):
            if not set(map(s.column, join[0])) & set(map(s.column, seq[k][1])):
                continue
            live = (start - set(join[0])) | set(join[1])
            if len(live) != len(start) - 1 or overflow(live):
                continue
            log["first"] += 1
            replay(live, k, [join], False, [[k, join]], 0, 0)

    stock.run(times, inputs, visit)
    return [dict(log), examples]
