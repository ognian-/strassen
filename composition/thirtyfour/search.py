"""Capped clade reads with strict queue equivalence and double primary edits."""

from ..thirtythree.search import earlier, p
from ..thirtytwo.common import prev
from ..twentyeight.probes import trace, distances
from .. import planar_pilot as trees
from itertools import combinations
from functools import cache
from time import perf_counter
from collections import Counter


def benchmark(size, times):
    def mask(t, a):
        if not t:
            return 0, a + 1
        u, b = mask(t[0], a)
        v, c = mask(t[1], b)
        return u | v | 1 << index[a, c], c

    start = perf_counter()
    index = {
        (i, j): k
        for k, (i, j) in enumerate(
            (i, j) for i in range(size) for j in range(i + 2, size + 2)
        )
    }
    bits = [mask(t, 0)[0] for t in trees.trees(size)]
    setup = perf_counter() - start
    rows = trees.loop_rows(size)
    out = {}
    for name, pairs in trees.edges(size).items():
        graph = [[] for _ in rows]
        for i, j in sorted(pairs):
            graph[i].append(j)
            graph[j].append(i)
        bounds = [max(abs(c[i] - c[j]) for i, j in pairs) for c in zip(*rows)]
        start = perf_counter()
        step = max((bits[i] & ~bits[j]).bit_count() for i, j in pairs)
        cap = (size - 2 + step) // step
        cost = setup + perf_counter() - start
        counts = Counter()
        elapsed = Counter()
        gain = -cost
        first = 0
        for g, target in enumerate(rows):
            if size > 6 and g % 47:
                continue
            exact = distances(graph, g)
            old = [
                max(
                    (abs(x - y) + d - 1) // d if d else 0
                    for x, y, d in zip(row, target, bounds)
                )
                for row in rows
            ]
            start = perf_counter()
            eager = [
                max(h, ((v & ~bits[g]).bit_count() + step - 1) // step)
                for h, v in zip(old, bits)
            ]
            elapsed["eager"] += perf_counter() - start
            start = perf_counter()
            lazy = [
                h
                if h >= cap or i == g
                else max(h, ((bits[i] & ~bits[g]).bit_count() + step - 1) // step)
                for i, h in enumerate(old)
            ]
            cost2 = perf_counter() - start
            elapsed["lazy"] += cost2
            gain -= cost2
            assert eager == lazy
            counts["skipped"] += sum(i == g or h >= cap for i, h in enumerate(old))
            for s, length in exact.items():
                if s == g or size > 6 and s % 19:
                    continue
                for sign in [1, -1]:
                    counts["trials"] += 1
                    result = {}
                    for key in (
                        ["old", "lazy"] if counts["trials"] % 2 else ["lazy", "old"]
                    ):
                        stamp = perf_counter()
                        result[key] = trace(
                            s, g, graph, old if key == "old" else lazy, sign
                        )
                        dur = perf_counter() - stamp
                        gain += dur if key == "old" else -dur
                        elapsed[key + "_trace"] += dur
                        counts[key + str(sign)] += len(result[key][1])
                    if gain > 0 and not first:
                        first = counts["trials"]
                    assert result["lazy"] == trace(s, g, graph, eager, sign)
                    assert (
                        result["old"][0] == length == result["lazy"][0]
                        and result["old"][2] == result["lazy"][2]
                    )
        times[name] = [cost, elapsed, first, gain]
        out[name] = counts
    return out


def placements(third=False):
    req = earlier("probes")["joint"]["keyed"]["minimal"]
    graph = [set() for _ in range(132)]
    for edges in trees.edges(6).values():
        for i, j in edges:
            graph[i].add(j)
            graph[j].add(i)
    D = [distances(graph, i) for i in range(132)]
    out = []
    for tag, P, best, (depot, sites, _), _ in prev("travel"):
        fees = [1] * 132 if tag == "unit" else p.get("probes", p.XXVI)["costs"]
        spare = sorted(set(range(132)) - set(sites))
        mask = sum(1 << j for j in sites)
        hist = Counter()

        @cache
        def quotes(m):
            return tuple(
                min(d[y] + fees[y] for y in range(132) if m >> y & 1) for d in D
            )

        def price(m):
            all_ = (1 << 132) - 1
            by = {1 << i: all_ for i in range(132) if m >> i & 1}
            for t in req:
                x = m & t
                assert x
                if x in by:
                    by[x] &= t
            cost = sum(fees[j] for j in range(132) if m >> j & 1)
            key = tuple(sorted(Counter(by.values()).items()))
            return cost, key

        groups = {}
        for count in range(4 if third else 3):
            for gone in combinations(sites, count):
                stay = mask ^ sum(1 << i for i in gone)
                need = [t for t in req if not t & stay]

                def feasible(left, unused, obligations, chosen):
                    if not obligations:
                        for more in combinations(sorted(unused), left):
                            yield tuple(sorted((*chosen, *more)))
                        return
                    if not left:
                        return
                    t = min(obligations, key=lambda t: sum(t >> j & 1 for j in unused))
                    avail = unused.copy()
                    for j in sorted(unused):
                        if t >> j & 1:
                            avail.remove(j)
                            yield from feasible(
                                left - 1,
                                avail,
                                [v for v in obligations if not v >> j & 1],
                                chosen + [j],
                            )

                for added in (
                    feasible(count, set(spare), need, [])
                    if count == 3
                    else combinations(spare, count)
                ):
                    add = sum(1 << i for i in added)
                    if any(not add & t for t in need):
                        continue
                    hist[count] += 1
                    groups.setdefault(price(stay | add), (gone, added))
        bests = []
        shared = []
        for (c, key), edit in sorted(groups.items()):
            q = [(quotes(m), mult) for m, mult in key]
            if third:
                # The original depot stays fixed. Enumerate the movable
                # warehouse and force at least two distinct failures there.
                for j in range(132):
                    if j == depot:
                        continue
                    rows = [(u[depot], u[j]) for u, n in q for _ in range(n)]
                    lim = max(
                        max(min(a, b) for a, b in rows), sorted(b for a, b in rows)[1]
                    )
                    bill = sum(min(a, b) for a, b in rows)
                    extra = sorted(b - min(a, b) for a, b in rows if b <= lim)
                    shared.append([c + lim, bill + sum(extra[:2]), depot, j, edit])
            # Precompute which warehouses serve each loss within the threshold.
            lb = max(min(u) for u, n in q)
            for lim in range(lb, lb + 25):
                covers = [
                    sum(1 << i for i, (u, n) in enumerate(q) if u[j] <= lim)
                    for j in range(132)
                ]
                full = (1 << len(q)) - 1
                found = [
                    (i, j)
                    for i, j in combinations(range(132), 2)
                    if covers[i] | covers[j] == full
                ]
                if found:
                    break
            assert found
            z = min((sum(n * min(u[i], u[j]) for u, n in q), i, j) for i, j in found)
            bests.append([c + lim, *z, edit])
        out.append(
            [
                tag,
                hist,
                len(groups),
                min(bests, default=None),
                min((x for x in bests if len(x[-1][0]) == 2), default=None),
                *(
                    [
                        min(shared),
                        min((x for x in shared if len(x[-1][0]) == 3), default=None),
                    ]
                    if third
                    else []
                ),
            ]
        )
    return out


def run(times, inputs):
    return dict(
        small=benchmark(6, times.setdefault("small", {})),
        large=benchmark(7, times.setdefault("large", {})),
        placements=placements(),
    )
