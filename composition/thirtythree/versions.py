"""Reconstruct an omitted root from paid fragments of the same version."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from multiprocessing import get_context

from ..thirty.common import earlier as old
from ..twentyeight import comparisons as c


def one(job):
    overlap, n, law, script, rows, *options = job
    weighted = bool(options)
    flags, work, z, w, _ = c.batch(list(c.population(28023, n, 6)))
    bills = z if law == 2 else w
    active = list(range(48))
    cache = {}
    out = []
    for changes, r in zip(script, rows, strict=True):
        for x, y in changes:
            active[active.index(x)] = y
        gs, rs = c.rows(
            (
                [sum(((x >> i) & 1) << j for j, i in enumerate(active)) for x in flags],
                work,
                [bills[j] for j in active],
            )
        )
        state = c.acquire(gs, rs)
        v = state.values
        key = tuple(sorted((k, x) for k, x in v.items() if x))
        if key not in cache:
            planner = c.Planner(14)
            optimum, counts = planner.solve(state.base, v)
            assert optimum == r[-1]
            supports = {k // 16 for k, x in key}
            root = max(planner.memo, key=int.bit_count)
            # Derive the reachable subproblem graph by subset union.
            part = [0] * 16384
            for m in supports:
                part[m] = m
            for i in range(14):
                for m in range(16384):
                    if m >> i & 1:
                        part[m] |= part[m ^ 1 << i]
            assert part[-1] == root
            candidates = sorted(
                set(planner.memo) - {root}, key=lambda m: (-m.bit_count(), m)
            )
            # The root dominates all. Intersect the strict dominators of
            # every parent, including all paths to a shared descendant.
            dom = {root: {root}}
            for m in [root, *candidates]:
                for j in range(14):
                    if m >> j & 1:
                        h = part[m ^ 1 << j]
                        if h not in planner.memo:
                            continue
                        if h not in dom:
                            dom[h] = dom[m] | {h}
                        else:
                            dom[h] &= dom[m] | {h}
            gains = {m: 0 for m in candidates}
            for h, ds in dom.items():
                for m in ds - {root}:
                    gains[m] += h.bit_count()
            # A node disappears if every parent disappears, or we buy the node.
            # Intersect singleton and pair cuts, absorbing any dominated pairs.
            pairs = {root: set()}
            parents = {m: set() for m in candidates}
            for m in [root, *candidates]:
                for j in range(14):
                    if m >> j & 1 and (h := part[m ^ 1 << j]) in parents:
                        parents[h].add(m)
            bonus = {}
            for h in candidates:
                e = iter(sorted(parents[h]))
                a = next(e)
                X, Y = dom[a] - {root}, pairs[a]
                for b in e:
                    W, Z = dom[b] - {root}, pairs[b]
                    Y = (
                        {p for p in Y if p in Z or W.intersection(p)}
                        | {p for p in Z if X.intersection(p)}
                        | {tuple(sorted((i, j))) for i in X - W for j in W - X}
                    )
                    X = X & W
                    Y = {p for p in Y if not X.intersection(p)}
                    if not X and not Y:
                        break
                assert X == dom[h] - {h, root}
                pairs[h] = Y
                for p in Y:
                    bonus[p] = bonus.get(p, 0) + h.bit_count()
            # An optimum has an antichain of at most four fragments.
            # Intersect all predecessor cut families, retaining minimal unions.
            from itertools import combinations

            cuts = {root: []}
            triples = set()
            near = {}
            for h in candidates:
                terms = {frozenset()}
                for node in sorted(parents[h]):
                    q = {x | y for x in terms for y in cuts[node] if len(x | y) <= 4}
                    terms = {x for x in q if not any(y < x for y in q)}
                    if not terms:
                        break
                cuts[h] = [*terms, frozenset([h])]
                for z in terms:
                    if len(z) == 3:
                        triples.add(tuple(sorted(z)))
                    if len(z) == 2:
                        a, b = z
                        near.setdefault(a, set()).add(b)
                        near.setdefault(b, set()).add(a)
                assert {tuple(sorted(z)) for z in terms if len(z) == 2} == pairs[h]
            ranked = sorted(candidates, key=lambda m: (-gains[m], m))

            def gain(pair):
                a, b = pair
                if a in dom[b] or b in dom[a]:
                    return max(gains[a], gains[b])
                return gains[a] + gains[b] + bonus.get(tuple(sorted(pair)), 0)

            from collections import defaultdict

            lost = defaultdict(set)
            for h, qs in cuts.items():
                for x in qs:
                    lost[tuple(sorted(x))].add(h)

            def workbyte(h):
                if not weighted:
                    return h.bit_count()
                return h.bit_count() * (1 + (h % 7)) + (
                    128 if len(cuts.get(h, ())) > 1 else 0
                )

            if weighted:
                gains = {m: sum(map(workbyte, lost[(m,)])) for m in candidates}
                ranked = sorted(candidates, key=lambda m: (-gains[m], m))

            def value(t):
                return sum(
                    workbyte(h)
                    for h in set().union(
                        *(
                            lost.get(z, ())
                            for k in (1, 2, 3, 4)
                            for z in combinations(t, k)
                        )
                    )
                )

            def consider(t):
                nonlocal winner
                t = tuple(sorted(t))
                winner = max(winner, (value(t), t))

            winner = (0, ())
            consider(ranked[:4])
            # Every nonsingleton minimal cut inside a winning bank
            # belongs to its union of such cuts. Complete with singletons.
            blocks = {k for k in lost if len(k) >= 2}
            unions = set(blocks)
            for x in blocks:
                if len(x) == 4:
                    continue
                for y in blocks:
                    if len(y) <= 3 and len(set(x) | set(y)) <= 4:
                        unions.add(tuple(sorted(set(x) | set(y))))
            for t in list(unions):
                if len(t) == 3:
                    for a in t:
                        for b in near.get(a, ()):
                            if b not in t:
                                unions.add(tuple(sorted((*t, b))))

            def fill(t, v, start):
                if len(t) == 4:
                    if v > winner[0]:
                        consider(t)
                    return
                for j in range(start, len(ranked)):
                    x = ranked[j]
                    if v + (4 - len(t)) * gains[x] <= winner[0]:
                        break
                    if x not in t:
                        fill((*t, x), v + gains[x], j + 1)

            for t in sorted(unions, key=len, reverse=True):
                fill(t, value(t), 0)
            fill((), 0, 0)
            costs = []
            for saved in [set(), set(ranked[:4]), set(winner[1]), {root}]:
                seen = set()
                q = [root]
                while q:
                    m = q.pop()
                    if m in seen or m in saved:
                        continue
                    seen.add(m)
                    for i in range(14):
                        if m >> i & 1:
                            q.append(part[m ^ 1 << i])
                costs.append([len(seen), sum(workbyte(m) for m in seen)])
            assert weighted or costs[0] == counts[:2]
            for m, (memo_value, order, ties) in planner.memo.items():
                assert (
                    memo_value.bit_length() <= 63
                    and ties.bit_length() <= 64
                    and len(order) <= 14
                )
            assert costs[0][1] - costs[2][1] == winner[0]
            # materialize the optimal order, its multiplicity and all tied first moves
            # price one unit per octet for the root and a dense 14-bit action mask
            ties = sum(
                1 << i
                for i in range(14)
                if root >> i & 1
                and planner.memo[part[root ^ 1 << i]][0]
                + sum(v.get(16 * h + i, 0) for h in supports if h >> i & 1)
                == planner.memo[root][0]
            )
            assert ties and ties >> planner.memo[root][1][0] & 1
            cache[key] = [
                len(out),
                costs,
                [
                    root,
                    ranked[:4],
                    winner[1],
                    len(triples),
                    planner.memo[root][-1],
                    ties,
                    *(
                        [
                            [
                                [
                                    [t, value(tuple(sorted(t)))]
                                    for n0 in range(min(len(g), 4) + 1)
                                    for t in combinations(g, n0)
                                ]
                                for g in (
                                    [sorted(set(ranked[:4]) | set(winner[1]))]
                                    if options == [3]
                                    else [ranked[:4], winner[1]]
                                )
                            ]
                        ]
                        if options in ([2], [3])
                        else []
                    ),
                ],
            ]
        before, costs, root = cache[key]
        assert r[3] == (before if before < len(out) else -1)
        out.append([before, costs, root])
    if weighted:
        return [overlap, n, law, out]
    prices = []
    for field in [0, 1]:
        for cap in (1, 2, 3):
            for level in range(4):
                dp = {(): 0}
                for r, (k, costs, root) in zip(rows, out):
                    nxt = {}
                    for saved, bill in dp.items():
                        value = r[4][5 + field]
                        if k in saved:
                            value = min(value, costs[level][field])
                        available = set(saved) | {k}
                        for evict in (
                            available - {k} if len(available) > cap else [None]
                        ):
                            after = tuple(sorted(available - {evict}))
                            nxt[after] = min(nxt.get(after, 10**18), bill + value + 34)
                    dp = nxt
                prices.append([field, cap, [0, 128, 128, 34][level], min(dp.values())])
    return [overlap, n, law, out, prices]


def run(times, inputs):
    panel = old("comparisons")
    jobs = []
    for i, run in enumerate(panel["runs"]):
        for j, (n, law) in enumerate(product((1, 2, 4, 6), (2, 3))):
            jobs.append((i, n, law, run["script"], run["rows"][8 * j : 8 * j + 8]))
    with ProcessPoolExecutor(2, mp_context=get_context("fork")) as pool:
        return list(pool.map(one, jobs))
