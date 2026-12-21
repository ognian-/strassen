"""One physical encoder across arrivals. Paid changes and third uses."""

from collections import defaultdict
from functools import cache
from itertools import combinations

from ..thirty import disclosure as ref
from ..thirty.disclosure import h
from .common import earlier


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
                E[0].add((z, *sorted((a, b))))
                for i, (u, v) in enumerate(zip(fut[x], fut[y]), 1):
                    if u != v:
                        E[i].add((z, *sorted((a, b))))

    @cache
    def solve(edges):
        return coloring(edges)

    out = []
    for i in range(64):
        tests = []
        for j in range(64):
            answers = [
                solve(tuple(sorted({(a, b) for z, a, b in E[i] if z >> j & 1 == t})))
                for t in (0, 1)
            ]
            tests.append((max(v[0] for v in answers), j, answers))
        out.append([i, [v[0] for v in tests], min(tests)])
    return out


def faces():
    charts = ref.f.prepare()[0][108, 161][0]
    out = []
    for _, _, changes, _ in ref.faces():
        ((_, a, b),) = changes
        for c in range(8):
            assert (b & ~a).bit_count() + max(0, (a & ~b).bit_count() - c) == 14 - c

            def slots(g):
                return [
                    q
                    for q in range(1 << g.bit_count())
                    if q.bit_count() == min(c, g.bit_count())
                ]

            def keep(g, q):
                return sum(
                    1 << k
                    for j, k in enumerate(
                        i for i in range(g.bit_length()) if g >> i & 1
                    )
                    if q >> j & 1
                )

            rows = []
            for q in slots(a & ~b):
                bank = b | keep(a & ~b, q)
                branches = []
                for x in charts:
                    if x in (a, b):
                        continue
                    paid = (b & ~a).bit_count() + (x & ~bank).bit_count()
                    r = min(
                        ((a & ~(x | keep(bank & ~x, v))).bit_count(), v)
                        for v in slots(bank & ~x)
                    )
                    branches.append([paid + r[0], x, r[1]])
                rows.append([max(t[0] for t in branches), q, branches])
            out.append(
                [
                    a,
                    b,
                    c,
                    min(rows),
                    max(min(r[-1][j][0] for r in rows) for j in range(2)),
                ]
            )
    return out


def delayed():
    table = earlier("advice")["shared"]
    out = []
    for a, b in combinations(sorted(table), 2):
        seq = list(zip(table[a], table[b], strict=True))

        def price(j, t, d):
            r = seq[j][t]
            return r[1] * r[-1][d][0] if r[-1][d] else 10**8

        @cache
        def tail(j, last, d):
            if j == len(seq):
                return 0, ()
            return min(
                (price(j, t, d) + (last != t) + z, (t, *w))
                for t in (0, 1)
                for z, w in [tail(j + 1, t, d)]
            )

        dp = {None: {(0, 0, 0): ()}}
        for j in range(len(seq) + 1):
            scores = []
            nxt = defaultdict(dict)
            for x, front in dp.items():
                for cost, path in front.items():
                    suffix = [tail(j, x, d) for d in range(3)]
                    z = [u + r[0] for u, r in zip(cost, suffix)]
                    if max(z) < 10**8:
                        scores.append([max(z), sum(z), z, path, suffix])
                    if j < len(seq):
                        for t in (0, 1):
                            v = tuple(
                                u + price(j, t, d) + (x != t)
                                for d, u in enumerate(cost)
                            )
                            if max(v) >= 10**8:
                                continue
                            f = nxt[t]

                            def dom(p, q):
                                return all(a <= b for a, b in zip(p, q))

                            if any(dom(r, v) for r in f):
                                continue
                            for r in list(f):
                                if dom(v, r):
                                    del f[r]
                            f[v] = (*path, t)
            if scores:
                out.append([a, b, j, min(scores), min(scores, key=lambda r: r[1])])
            dp = nxt
    return out


def variable(q, upper):
    # The first symbol starts at zero. A received prefix must never
    # lie in both radius-one balls, including at the first stop.
    def words(cap, p=(), fee=0):
        if len(p) >= 3:
            yield fee, p
        for x in range(q):
            c = fee + 1 + x + abs(x - (p[-1] if p else 0))
            if c <= cap:
                yield from words(cap, (*p, x), c)

    for cap in range(3, upper + 1):
        pool = sorted(words(cap))
        compatible = []
        for i, (fee, w) in enumerate(pool):
            compatible.append(
                sum(
                    1 << j
                    for j, (_, v) in enumerate(pool[:i])
                    if sum(x != y for x, y in zip(w, v)) >= 3
                )
            )
        best = None

        def choose(mask, cost, seq):
            nonlocal best
            if len(seq) == 4:
                if best is None or cost < best[0]:
                    best = [cost, seq]
                return
            while mask:
                b = 1 << (mask.bit_length() - 1)
                mask -= b
                i = b.bit_length() - 1
                if best and cost + pool[i][0] + 3 * (3 - len(seq)) >= best[0]:
                    continue
                choose((mask | b) & compatible[i], cost + pool[i][0], seq + [pool[i]])

        choose((1 << len(pool)) - 1, 0, [])
        if best:
            return [cap, len(pool), *best]
    raise ValueError(q)


def run(times, inputs):
    return dict(
        variable=[variable(q, 18) for q in (2, 3, 4)],
        harmonics=harmonics(),
        faces=faces(),
        laws=delayed(),
    )
