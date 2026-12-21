"""One physical encoder across arrivals. Paid changes and third uses."""

from collections import defaultdict
from functools import cache
from itertools import combinations, product

from ..thirty import disclosure as ref
from ..thirty.disclosure import d, h
from .common import earlier, old


def coloring(edges):
    # Clique and greedy coloring, exact backtracking if they differ.
    graph = defaultdict(set)
    for i, j in edges:
        graph[i].add(j)
        graph[j].add(i)
    order = sorted(graph, key=lambda i: (-len(graph[i]), i))
    clique = []
    for i in order:
        if graph[i].issuperset(clique):
            clique.append(i)

    def search(n):
        colors = {x: i for i, x in enumerate(clique)}

        def dfs():
            if len(colors) == len(order):
                return True
            k = max(
                (i for i in order if i not in colors),
                key=lambda j: len({colors.get(x, -1) for x in graph[j]}),
            )
            bad = {colors.get(x) for x in graph[k]}
            for i in range(min(n, max(colors.values(), default=-1) + 2)):
                if i not in bad:
                    colors[k] = i
                    if dfs():
                        return True
                    del colors[k]
            return False

        return colors if dfs() else None

    for n in range(max(1, len(clique)), 65):
        z = search(n)
        if z is not None:
            assert all(z[a] != z[b] for a, b in edges)
            return [n, clique, sorted(z.items())]


def harmonics():
    panel = h.get("harmonics", h.XXVI)["wire"]
    lo = h.lattice(6)[0]
    E = defaultdict(set)
    for k, group in enumerate(panel["groups"]):
        f = set(group)
        ans = {m: h.menu(m, f, lo) for m in f}
        fut = {m: tuple(ans.get(m | x) for x in lo[1:]) for m in f}
        for z, options in h.arrivals(6, ans).items():
            for (x, a), (y, b) in combinations(options, 2):
                if ans[x] != ans[y] or fut[x] == fut[y]:
                    continue
                assert a != b
                E[0].add(tuple(sorted((a, b))))
                for i, (u, v) in enumerate(zip(fut[x], fut[y]), 1):
                    if u != v:
                        E[i].add(tuple(sorted((a, b))))
    return [[i, len(E[i]), *coloring(E[i])] for i in range(64)]


def incidence():
    table = earlier("advice")["shared"]
    out = []
    for i in range(3):
        for a, b in combinations(sorted(table), 2):
            dp = {None: (0, 0, [])}
            for pair in zip(table[a], table[b], strict=True):
                nxt = {}
                for j, t in enumerate(pair):
                    if not t[-1][i]:
                        continue
                    nxt[j] = min(
                        (
                            v + t[1] * t[-1][i][0] + int(x != j and x is not None),
                            n + int(x != j and x is not None),
                            q + [j],
                        )
                        for x, (v, n, q) in dp.items()
                    )
                dp = nxt
                if not dp:
                    break
            if dp:
                out.append([i, a, b, *min(dp.values())])
    return out


def travel(q, k, n):
    if k == 1:
        return [0, 0, [[]]]
    # Translate and permute columns only for generating equality patterns.
    # Absolute symbol costs require an explicit choice of each label.
    # Retain Pareto-minimal vectors of travel after each position.
    pairs = list(combinations(range(k), 2))
    dp = {(0,) * len(pairs): {(0,) * k: []}}
    for j in range(n):
        nxt = defaultdict(dict)
        for rem, plans in dp.items():
            for col in product(range(q), repeat=k):
                y = tuple(
                    min(3, r + int(col[a] != col[b])) for (a, b), r in zip(pairs, rem)
                )
                if min(y) + n - j - 1 < 3:
                    continue
                for c, w in plans.items():
                    z = tuple(x + v + 1 for x, v in zip(c, col))
                    if z not in nxt[y]:
                        nxt[y][z] = w + [col]
        dp = nxt
    return min([max(z), sum(z), w] for z, w in dp[(3,) * len(pairs)].items())


def dispatch():
    from ..twentyfive.fold import cover, graph

    cells = d.get("dispatch", d.XXIV)["cells"]
    n, fail, groups = graph(cells, 1)
    picked = cover(groups)[0]
    # The insert is public after the initial state, before disclosure.
    # Its image must have common output, then the empty arm resets.
    for g in picked:
        for i in [0, *[1 << j for j in range(9)]]:
            for row in cells:
                y = row[g[0] | i]
                for x in g:
                    y &= row[x | i]
                assert y
    from ..thirty.fold import good

    contents = list(map(tuple, picked))
    updates = []
    for g in picked:
        row = []
        for j in range(9):
            goal = tuple(sorted({x | 1 << j for x in g}))
            slot = next(
                (i for i, G in enumerate(contents) if set(goal) <= set(G)), None
            )
            if slot is None:
                slot = next((i for i, G in enumerate(contents) if good(G + goal)), None)
            if slot is None:
                slot = len(contents)
                contents.append(())
            contents[slot] = tuple(sorted(set(contents[slot] + goal)))
            row.append(slot)
        updates.append(row)
    assert all(good(t) for t in contents)
    # A common class must have a valid immediate reply on any
    # insertion, and its image under each permitted b must have a
    # common reply after up to three further insertions.
    _, _, final = graph(cells, 3)

    def maximal(seq):
        out = []
        for g in sorted(seq, key=lambda z: (-len(z), z)):
            if not any(set(g) <= set(q) for q in out):
                out.append(g)
        return out

    @cache
    def refine(g, b):
        if len(g) == 1:
            return [g]
        possible = {tuple(x for x in g if x | b in t) for t in final}
        return maximal(possible - {()})

    lower = []
    classes = [groups]
    for mask in range(512):
        if mask:
            b = mask & -mask
            classes.append(sorted({u for g in classes[mask ^ b] for u in refine(g, b)}))
        lower.append(len(cover(classes[mask])[0]))
    assert lower[0] == len(picked)
    return dict(
        edges=n,
        failures=len(fail),
        hold=len(picked),
        groups=picked,
        lower=lower,
        relaxed=tariffs(lower),
        updates=updates,
        contents=contents,
        literal=tariffs([len(contents)] + [512] * 511),
    )


def tariffs(costs):
    tab = ref.earlier("dispatch")
    cells = d.get("dispatch", d.XXIV)["cells"]
    hold = costs[0]

    @cache
    def depth(edits):
        return (len(d.groups([[v[t] for t in edits] for v in cells])) - 1).bit_length()

    cases = [
        (t, [x] + [x | 1 << j for j in range(9)])
        for x, _, t, *other in d.get("dispatch", d.XXVI)["rows"]
        if t != other[-1]
    ]
    out = []
    for demand, size, count, policies in tab["results"]:
        allowed = [
            m
            for m in range(1, 1024)
            if all(
                depth(tuple(sorted({x for i, x in enumerate(opts) if m >> i & 1}))) <= t
                for t, opts in cases
                if not demand or t == demand
            )
        ]
        assert d.partitions(set(allowed), 10)[:2] == (size, count)

        @cache
        def choose(m, k, w):
            if not m:
                return (0, ()) if not k else (10**6, ())
            if k <= 0:
                return (10**6, ())
            z = (10**6, ())
            for a in allowed:
                if a & m != a or not a & m & -m:
                    continue
                h = a >> 1
                cost = costs[h]
                if cost > w:
                    continue
                t, v = choose(m ^ a, k - 1, w)
                z = min(z, (cost * a.bit_count() + t, (a, *v)))
            return z

        for k, *_ in policies:
            for w in sorted(set(costs)):
                t, v = choose(1023, k, w)
                if t < 10**6:
                    break
            out.append([demand, k, w, t, v, hold])
    return out


def run(times, inputs):
    panel = old("disclosure")
    f = ref.faces()
    assert [z[1] for z in f] == [7, 7]
    pairs = []
    for _, _, changes, _ in f:
        ((key, a, b),) = changes
        for c in range(8):
            # Return to the first chart with c released positions cached.
            pairs.append(
                [key, a, b, c, (b & ~a).bit_count() + max(0, (a & ~b).bit_count() - c)]
            )
    return dict(
        three=pairs,
        incidence=incidence(),
        harmonics=harmonics(),
        codes=[[q, k, n, travel(q, k, n)] for q, k, n, w in panel["codes"] if q > 2],
        dispatch=dispatch(),
    )
