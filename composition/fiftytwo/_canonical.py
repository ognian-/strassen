"""Replay the three loans after making all signs canonical."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fortythree.stock import s


def canonical(records, bank, near, selector):
    """For each pending join choose the eventual split, before dating any undo."""
    keys = {}
    values = []
    columns = []

    def index(v):
        if v not in keys:
            keys[v] = len(keys)
            values.append(v)
            columns.append(s.column(v))
        return keys[v]

    def side(h):
        return tuple(sorted(index(v) for v in sorted(h)))

    start = frozenset(side(bank.live))
    protected = frozenset(side(bank.sealed | {bank.G, bank.Z}))
    report = Counter()
    starts = Counter()
    entry = Counter()
    classes = Counter()
    winners = Counter()
    landed = Counter()
    actual = Counter()
    dates = Counter()
    routes = {}
    p = s.prior

    @cache
    def middles(i, j):
        return tuple(index(m) for _, (m,) in s.joins(values[i], values[j]))

    @cache
    def splits(v):
        m = values[v]
        ways = set()
        for a in range(3):
            for y in near[m[a]]:
                z = p.old.sub(m[a], y)
                if y >= z:
                    continue
                pair = side(
                    p.split((m, p.old.replace(m, a, y), p.old.replace(m, a, z)))[1]
                )
                if not protected.intersection(pair):
                    ways.add(pair)
        return tuple(sorted(ways))

    def joins(live, avoid):
        for x, y in combinations(sorted(live - protected - avoid), 2):
            for v in middles(x, y):
                yield (x, y), v

    def overflow(live):
        return len(live) - len({columns[x] for x in live})

    counts = Counter()

    @cache
    def inventory(deltas):
        # The first two completed join/split pairs would leave this signed difference.
        D = Counter()
        for a, b in deltas:
            D.subtract(a)
            D.update(b)
        return test(tuple(sorted((v, n) for v, n in D.items() if n)))

    @cache
    def test(diff):
        base = Counter(target)
        base.update(dict(diff))
        C = Counter()
        for v, h in base.items():
            C[columns[v]] += h
        if min(C.values()) < 0:
            control = "column"
        elif sum(max(0, c - 1) for c in C.values()) > 1:
            control = "overflow"
        elif any(n not in (0, 1) for n in base.values()):
            control = "value"
        else:
            control = "pass"
        missing = frozenset(x for x, n in base.items() if n < 0)
        extra = frozenset(x for x, n in base.items() if n > 1)
        available = frozenset(x for x, n in base.items() if n > 0)
        assert base.total() == 31
        classes[len(missing)] += 1
        if (
            len(missing) > 2
            or len(extra) > 2
            or any(n < -1 or n > 2 for n in base.values())
        ):
            return control, ()
        # If the third changes the result the input and output pairs are disjoint.
        fixes = []
        for a, v in joins(available, set()):
            if not extra.issubset(a):
                continue
            for b in splits(v):
                if not missing.issubset(b) or available.intersection(b):
                    continue
                final = (available.difference(a) | extra | set(b)) - missing
                assert len(final) == 31
                if overflow(final) <= 1:
                    fixes.append((a, v, b))
        return control, tuple(fixes)

    def advance(live, i):
        if i == len(seq):
            return
        a, b = seq[i]
        if not live.issuperset(a):
            return
        after = live.difference(a).union(b)
        if len(after) == len(live) - len(a) + len(b) and not overflow(after):
            return after

    def opened(live, i, debts):
        avoid = set(seq[i][0]) | {q[1] for q in debts}
        for pair, v in joins(live, avoid):
            after = live.difference(pair).union([v])
            if len(after) == len(live) - 1 and not overflow(after):
                yield pair, v, after

    def save(ops, live, peak, changes, third):
        assert len(live) == 31
        taken = [a for i, a, b in ops if len(a) == 2]
        given = [b for i, a, b in ops if len(b) == 2]
        # Observed multiplicity equality, stronger than equality of signed sums.
        assert sorted(taken) == sorted(given) and live == target
        mode = (len(taken), changes, third, peak)
        winners[mode] += 1
        landed[mode, k0] = 1
        if not peak:
            full = list(seq)
            for i, a, b in reversed(ops):
                full.insert(i, (a, b))
            routes.setdefault(tuple(full), set()).add(mode)
            if len(taken) == 1:
                dates[ops[1][0] - ops[0][0]] += 1

    def tail(live, i, debts, ops, peak, more, changes, third=0):
        # more=None after the last loan, otherwise (allow exact, list of replacements).
        while True:
            after = advance(live, i)
            if after is None:
                break
            live = after
            i += 1
        if i == len(seq) and not debts:
            if more is None or more[0]:
                save(ops, live, peak, changes, third)
            return
        if more is not None and i < len(seq) and not live.issuperset(seq[i][0]):
            exact, alternates = more
            for a, v, after in opened(live, i, debts):
                pairs = ([a] if exact else []) + [
                    b for t, u, b in alternates if a == t and v == u
                ]
                for b in pairs:
                    actual["exact" if a == b else "changed"] += 1
                    tail(
                        after,
                        i,
                        debts + [(a, v, b)],
                        ops + [(i, a, (v,))],
                        peak,
                        None,
                        changes + int(a != b),
                        int(a != b),
                    )
        for j, (a, v, b) in enumerate(debts):
            if v not in live:
                continue
            after = live.difference([v]).union(b)
            if len(after) == len(live) + 1 and (h := overflow(after)) <= 1:
                tail(
                    after,
                    i,
                    debts[:j] + debts[j + 1 :],
                    ops + [(i, (v,), b)],
                    max(peak, h),
                    more,
                    changes,
                    third,
                )

    def visit(live, i, debts, ops, peak, deltas):
        # Visit the first loan. On taking the second we fix the unordered
        # outputs of all pending splits and filter before assigning dates.
        while True:
            after = advance(live, i)
            if after is None:
                break
            live = after
            i += 1
        if i == len(seq) and not debts:
            save(ops, live, peak, len(deltas), 0)
            return
        if i < len(seq) and not live.issuperset(seq[i][0]):
            for a, v, after in opened(live, i, debts):
                # The first join has already been made on this branch.
                report["second"] += 1
                pending = debts + [(a, v)]
                report["pending" + str(len(pending))] += 1
                for pairs in product(*(splits(u) for t, u in pending)):
                    changes = deltas + [
                        (t, b) for (t, u), b in zip(pending, pairs) if t != b
                    ]
                    reason, alternates = inventory(tuple(sorted(changes)))
                    counts[reason] += 1
                    if alternates:
                        counts["replaceable"] += 1
                    if reason != "pass" and not alternates:
                        continue
                    fixed = [(t, u, b) for (t, u), b in zip(pending, pairs)]
                    tail(
                        after,
                        i,
                        fixed,
                        ops + [(i, a, (v,))],
                        peak,
                        (reason == "pass", alternates),
                        len(changes),
                    )
        for j, (a, v) in enumerate(debts):
            if v not in live:
                continue
            for b in splits(v):
                after = live.difference([v]).union(b)
                if len(after) == len(live) + 1 and (h := overflow(after)) <= 1:
                    visit(
                        after,
                        i,
                        debts[:j] + debts[j + 1 :],
                        ops + [(i, (v,), b)],
                        max(peak, h),
                        deltas + ([(a, b)] if a != b else []),
                    )

    target = None
    for k0, (word, k) in enumerate(records):
        seq = tuple((side(a), side(b)) for a, b in word)
        W = Counter(start)
        for a, b in seq:
            W.subtract(a)
            W.update(b)
        assert all(n in (0, 1) for n in W.values())
        goal = frozenset(+W)
        if target is None:
            target = goal
        assert target == goal
        live = start
        for i in range(k):
            live = advance(live, i)
            assert live is not None
        a, b = seq[k]
        assert live.issuperset(a) and advance(live, k) is None
        starts[k] += 1
        for pair, v, after in opened(live, k, []):
            if {columns[r] for r in pair}.isdisjoint(columns[u] for u in b):
                continue
            entry[k] += 1
            report["first"] += 1
            visit(after, k, [(pair, v)], [(k, pair, (v,))], 0, [])
    counts["states"] = test.cache_info().currsize

    landed_by_join = {}
    reached = Counter()
    for mode, k0 in landed:
        reached[mode] += 1
        landed_by_join.setdefault(mode[0], set()).add(k0)
    assert all(S == landed_by_join[1] for S in landed_by_join.values())
    assert landed_by_join[1] == {j for j, (_, k) in enumerate(records) if k == 5}
    return {
        "entries": [[k, n, entry[k]] for k, n in sorted(starts.items())],
        "search": dict(report),
        "tests": dict(counts),
        "deficit": sorted(classes.items()),
        "replays": dict(actual),
        "terms": [[mode, n, reached[mode]] for mode, n in sorted(winners.items())],
        "delays": sorted(dates.items()),
        "verified": verify(bank, selector, routes, values, target),
    }


def verify(bank, selector, routes, values, target, every_single=True):
    """Use actual Plan 29 witnesses. Check each local equation once and all orders."""
    from plan29_input import hydrate_bridge_node

    p = s.prior

    @cache
    def instruction(key):
        return tuple(tuple(sorted(values[i] for i in side)) for side in key)

    @cache
    def witness(x):
        return bank.table[x] if x in bank.table else p.old.wire(x)

    @cache
    def term(v):
        return witness(values[v])

    known = dict(zip((bank.target, bank.fwd, bank.back), bank.nodes[:3]))
    actions = {}
    columns = {}

    def bits(side):
        return sum(1 << v for v in side)

    def occupied(side):
        ids = [columns.setdefault(term(v).column, len(columns)) for v in side]
        assert len(set(ids)) == len(ids)
        return sum(1 << j for j in ids)

    used = sorted({key for word in routes for key in word})
    tags = {}
    for key in used:
        op = instruction(key)
        if op in known:
            node = known[op]
        else:
            node = p.old.zero(*([witness(x) for x in side] for side in op), 0)
        assert tuple(Counter(term(v) for v in side) for side in key) == (
            Counter(node.required_terms),
            Counter(node.produced_terms),
        )
        assert not set(op[0]).intersection(bank.sealed)
        tags[key] = node
        a, b = key
        actions[key] = bits(a), bits(b), occupied(a), occupied(b)
    assert selector(list(tags.values()))
    idx = {v: i for i, v in enumerate(values)}
    first = tuple(idx[v] for v in sorted(bank.live))
    assert Counter(term(v) for v in first) == bank.initial
    live0, prior = bits(first), occupied(first)
    last = bits(target)
    buckets = Counter()
    hist = Counter()
    examples = []
    picked = set()
    bags = set()
    for word, modes in sorted(routes.items()):
        n = (len(word) - 16) // 2
        live, space, peak = live0, prior, len(first)
        for key in word:
            take, give, before, after = actions[key]
            assert live & take == take and space & before == before
            live ^= take
            space ^= before
            assert not (live & give or space & after)
            live |= give
            space |= after
            peak = max(peak, live.bit_count())
        assert live == last and peak <= int(bank.interface["peak_ceiling"])
        bag = tuple(sorted(word))
        if bag not in bags:
            assert all(
                p.old.prior.guards([tags[a] for a in word], bank.interface).values()
            )
            bags.add(bag)
        hist[n, peak] += 1
        buckets[tuple(sorted(modes))] += 1
        key = (tuple(sorted(modes)), peak)
        if (every_single and n == 1) or key not in picked:
            proof = bank.hydrate([instruction(k) for k in word])
            assert max(proof["heights"]) == peak and selector(
                [hydrate_bridge_node(v) for v in proof["steps"]]
            )
            examples.append((n, peak, word))
            picked.add(key)

    # Keep compact full words for every one-join replay plus each new class.
    keep = sorted(
        set(first)
        | {v for _, _, word in examples for e in word for side in e for v in side}
    )
    rank = {v: i for i, v in enumerate(keep)}

    def key(side):
        return sorted(rank[v] for v in side)

    return {
        "local": len(tags),
        "bags": len(bags),
        "histogram": sorted(hist.items()),
        "origins": sorted(buckets.items()),
        "initial": key(first),
        "terminal": key(target),
        "values": [
            [[i * r for i, r in enumerate(a, 1) if r] for a in values[v]] for v in keep
        ],
        "orders": [
            [n, peak, [[key(a), key(b)] for a, b in word]] for n, peak, word in examples
        ],
    }
