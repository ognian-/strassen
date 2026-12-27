"""Recompute the original lists with outgoing packets quotiented by immutable entries."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product

from ._rdic import packed, paint


def model(v):
    hubs = {}
    for i, (a, *_) in enumerate(v.trials):
        hubs.setdefault(a, []).append(i)
    order = {x: i for i, x in enumerate(v.snap)}
    exposed = set().union(*(v.cone[u] for u in hubs))
    fixed = {}
    emitted = {}
    for y, pairs in v.sent.items():
        fixed[y] = set().union(*(g for a, g in pairs.items() if a not in exposed))
        emitted[y] = {
            a: frozenset(g - fixed[y]) for a, g in pairs.items() if a in exposed
        }

    def route(u, B):
        out = v.send(u, B)
        return tuple(
            sorted(
                (y, u, frozenset(out[y] - fixed[y]))
                for y in {t for t, *_ in v.edges[u]}
                if (out[y] - fixed[y]) != emitted[y].get(u, frozenset())
            )
        )

    kinds = {}
    direct = {}
    count = {}
    for a, h in hubs.items():
        g, _, c, *_ = v.snap[a]
        d = defaultdict(list)
        for i in h:
            B = packed(g, c | dict(v.trials[i][1]))
            d[route(a, B)].append(i)
        kinds[a] = [ids[0] for ids in d.values()]
        for sent, ids in d.items():
            direct[ids[0]] = sent
            count[ids[0]] = len(ids)

    @lru_cache(maxsize=20000)
    def change(a, msgs):
        groups = tuple(sorted(fixed[a].union(*(emitted[a] | dict(msgs)).values())))
        before = v.snap[a]
        if groups == before[0]:
            return None
        after = paint(v.bad[a], groups)
        return (
            len(after[3]) - len(before[3]),
            after[4] - before[4],
            route(a, after[3]),
        )

    def evaluate(ids):
        # Queue only changed destinations. All predecessors have a
        # lower topological number, including when a patch is installed.
        queue = defaultdict(list)
        edits = {v.trials[i][0]: i for i in ids}
        for a in edits:
            queue[a] = []
        width = bill = 0
        while queue:
            a = min(queue, key=order.__getitem__)
            incoming = queue.pop(a)
            choice = change(a, tuple(incoming)) if incoming else None
            if a in edits:
                if choice is not None:
                    return None
                i = edits[a]
                bill += v.trials[i][3][0]
                out = direct[i]
            elif choice is not None:
                w, b, out = choice
                width += w
                bill += b
            else:
                continue
            for y, u, g in out:
                queue[y].append((u, g))
        return width, bill

    return hubs, kinds, count, evaluate


def solve(v):
    hubs, kinds, count, calc = model(v)
    n = Counter()
    payment = Counter()
    widths = Counter()
    examples = {}
    cones = {u: v.cone[u] for u in hubs}

    def check(ids):
        out = v.evaluate(ids, require_same=True)
        assert calc(ids) == (
            None if out is None else (out[0] - v.extra, out[1] - v.bill)
        )

    @lru_cache(None)
    def price(i):
        w, b = calc((i,))
        assert not w
        return b

    @lru_cache(None)
    def pair(i, j):
        if not cones[v.trials[i][0]] & cones[v.trials[j][0]]:
            return 0
        z = calc((i, j))
        if z is None:
            return None
        assert z[0] == 0
        return z[1] - price(i) - price(j)

    def save(kind, ids):
        if kind in examples:
            return
        table = []
        for k in range(4):
            for t in combinations(ids, k):
                check(t)
                table.append([t, calc(t)])
        examples[kind] = {
            "ids": ids,
            "names": [v.trials[i][:2] for i in ids],
            "table": table,
        }

    for u, vv, w in combinations(hubs, 3):
        q = len(hubs[u]) * len(hubs[vv]) * len(hubs[w])
        n["distinct"] += q
        if not cones[u] & cones[vv] & cones[w]:
            continue
        n["common"] += q
        for i, j in product(kinds[u], kinds[vv]):
            x = pair(i, j)
            if x is None:
                n["pairs_refused"] += count[i] * count[j] * len(hubs[w])
                continue
            for k in kinds[w]:
                y = pair(i, k)
                z = pair(j, k)
                m = count[i] * count[j] * count[k]
                if y is None or z is None:
                    n["pairs_refused"] += m
                    continue
                ids = (i, j, k)
                n["compressed"] += 1
                n["pairwise"] += m
                b = calc(ids)
                if b is None:
                    n["triple_refused"] += m
                    save("refused", ids)
                    continue
                charge = b[1] - price(i) - price(j) - price(k) - x - y - z
                payment[charge] += m
                widths[b[0]] += m
                if charge:
                    n["third"] += m
                    save("negative" if charge < 0 else "positive", ids)
                if b[0]:
                    save("width", ids)
                if x == y == z == 0:
                    n["additive_pairs"] += m
                    if charge:
                        n["hidden"] += m
                        save("hidden", ids)
    assert n["common"] == n["pairs_refused"] + n["pairwise"]
    assert n["pairwise"] == n["triple_refused"] + sum(payment.values())
    assert sum(count.values()) == len(v.trials)
    price.cache_clear()
    pair.cache_clear()
    return n, payment, widths, examples
