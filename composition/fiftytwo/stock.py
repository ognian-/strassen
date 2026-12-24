"""Test raw and normalized complements in the three-join stock search."""

from collections import Counter

from ..fortythree import stock
from ._canonical import canonical


def run(times, inputs):
    log = Counter()
    examples = []
    s = stock.s
    expected = Counter()
    errors = Counter()
    states = set()
    missing = set()

    def visit(seq, k, bank, near):
        # XLIII formed a split with canonical factors but kept the raw
        # complement for the restore. Establish exactly where the labels differ.
        bad = [v for a, b in seq for v in a if v != s.prior.signed(v)]
        assert len(bad) == 1 and all(v == s.prior.signed(v) for a, b in seq for v in b)
        errors[bad[0]] += 1
        word = tuple(
            tuple(tuple(sorted(s.prior.signed(v) for v in side)) for side in op)
            for op in seq
        )
        expected[word, k] += 1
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

        def orders(q, ops):
            # Either of the first two joins may be inverted to a different
            # split. A third is a temporary excursion with zero net effect.
            first = [h for _, h in ops if len(h[0]) == 2][:2]
            return (
                alternatives(tuple(map(tuple, q)))
                if any(q is e for e in first)
                else [q[0]]
            )

        def net(live, i, debts, ops):
            # A third join with exact restoration has zero net effect.
            # No choice of date can compensate a signed terminal deficit.
            from itertools import product

            V = Counter(live)
            for x, y in seq[i:]:
                V.subtract(x)
                V.update(y)
            for q in debts:
                V.subtract(q[1])
            reasons = Counter()
            for pairs in product(*(orders(q, ops) for q in debts)):
                W = V.copy()
                for pair in pairs:
                    W.update(pair)
                assert W[bad[0]] == -1
                states.add(frozenset((v, n) for v, n in W.items() if n))
                missing.add(frozenset(v for v, n in W.items() if n < 0))
                columns = Counter()
                for x, n in W.items():
                    columns[s.column(x)] += n
                if any(n < 0 for n in columns.values()):
                    reasons["column"] += 1
                elif sum(max(0, n - 1) for n in columns.values()) > 1:
                    reasons["overflow"] += 1
                elif any(n not in [0, 1] for n in W.values()):
                    reasons["value"] += 1
                else:
                    reasons["pass"] += 1
            log.update(reasons)
            return reasons["pass"]

        def replay(live, i, debts, done, ops, peak, delay):
            if i == len(seq) and not debts:
                assert len(live) == 31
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
                if a - live and done < 2:
                    if done:
                        log["pending" + str(len(debts))] += 1
                    if done and not net(live, i, debts, ops):
                        log["pruned"] += 1
                        # An exact third join cannot change the certificate.
                        return
                    log["miss" + str(len(debts))] += 1
                    for join in choices(live, a | {q[1][0] for q in debts}):
                        after = (live - set(join[0])) | set(join[1])
                        if len(after) != len(live) - 1 or overflow(after):
                            continue
                        log["second" if not done else "third"] += 1
                        replay(
                            after,
                            i,
                            debts + [join],
                            done + 1,
                            ops + [[i, join]],
                            peak,
                            delay,
                        )
            for q in debts:
                if not set(q[1]) <= live:
                    continue
                for pair in orders(q, ops):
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

    original = stock.run(times, inputs, visit)
    records = []
    result = {}

    def collect(seq, k, bank, near):
        records.append((tuple(seq), k))

    def audit(bank, near, selector):
        assert Counter(records) == expected
        result.update(canonical(records, bank, near, selector))

    normalized = stock.run(times, inputs, collect, normalize=True, audit=audit)
    assert original["results"] == normalized["results"]
    result["unmatched"] = [[x, s.prior.signed(x), n] for x, n in sorted(errors.items())]
    result["control"] = [len(states), len(missing)]
    return [dict(log), examples, result]
