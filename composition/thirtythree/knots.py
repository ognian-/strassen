"""Finite two-stage correction and eleven-pair middle trees."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, permutations

from ..twentyeight import adaptive as a
from ..twentyeight import odd as o
from ..twentysix.knots import matrix
from ..thirtytwo.common import earlier as old


def menu(prefix, width):
    X = sorted({x for _, x in a.histories(4)})
    words, ks = zip(*a.suff(4))
    t = [a.observe(x, ks) for x in X]
    labels = [ks.index(matrix(v)) for v in prefix]
    costs = [len(w) for w in words]
    order = sorted(range(len(ks)), key=costs.__getitem__)

    @cache
    def last(group):
        if len(group) <= 1:
            return (0, -1)
        return next(
            (
                (costs[i], i)
                for i in order
                if len({t[j][i] for j in group}) == len(group)
            ),
            (99, -1),
        )

    @cache
    def finish(c, s):
        if len(s) + (c >= 0) <= 1:
            return 0, -1
        best = 99, -1
        for i in order:
            if costs[i] >= best[0]:
                break
            # A spent candidate matching a clean reply would need
            # another two reads to distinguish it from the clean one.
            if c >= 0 and any(t[c][i] == t[j][i] for j in s):
                continue
            groups = {}
            for j in s:
                groups.setdefault(t[j][i], []).append(j)
            peak = 0
            for g in groups.values():
                if c >= 0:
                    g.append(c)
                peak = max(peak, last(tuple(sorted(g)))[0])
                if peak + costs[i] >= best[0]:
                    break
            best = min(best, (peak + costs[i], i))
        return best

    @cache
    def solve(ids):
        codes = {}
        pairs = [{} for _ in range(width)]
        for j, r in enumerate(t):
            q = tuple(r[i] for i in ids)
            if q in codes:
                return [None, [codes[q], j]]
            codes[q] = j
            for i in range(width):
                pairs[i].setdefault(q[:i] + q[i + 1 :], set()).add(j)
        answers = set(codes)
        # One value outside each observed alphabet represents all
        # substitutions not used in that coordinate.
        for i, mp in enumerate(pairs):
            col = {q[i] for q in codes} | {None}
            for p in mp:
                answers.update(p[:i] + (v,) + p[i:] for v in col)
        unique = set()
        for q in answers:
            c = codes.get(q, -1)
            g = set.union(
                *(pairs[i].get(q[:i] + q[i + 1 :], set()) for i in range(width))
            )
            g.discard(c)
            if len(g) + (c >= 0) > 1:
                unique.add((c, tuple(sorted(g))))
        high = 0
        for c, g in sorted(unique, key=lambda v: (v[0] < 0, -len(v[1]), v)):
            cost, i = finish(c, g)
            if cost >= 99:
                return [None, [c, g, i]]
            high = max(high, cost)
        return [sum(costs[i] for i in ids) + high, len(unique)]

    @cache
    def injective(ids):
        return len({tuple(row[i] for i in ids) for row in t}) == len(t)

    from itertools import combinations

    excluded = Counter()
    rows = []
    for ids in combinations_with_replacement(range(len(words)), width):
        q = next(
            (v for v in permutations(ids) if all(a != b for a, b in zip(v, labels))),
            None,
        )
        if not q:
            continue
        fee = sum(costs[i] for i in ids)
        if fee > 14:
            excluded["price"] += 1
        elif fee == 14 and not all(injective(h) for h in combinations(ids, width - 2)):
            excluded["pair"] += 1
        elif fee == 12 and not all(injective(h) for h in combinations(ids, width - 1)):
            excluded["neighbour"] += 1
        elif not injective(ids):
            excluded["clean"] += 1
        else:
            rows.append([q, *solve(ids)])
    best = min(((fee, q) for q, fee, _ in rows if fee), default=None)
    if best is None:
        return dict(words=words, rows=rows, excluded=excluded)
    # Rebuild a literal two-stage policy for the winner.
    from ..thirty.knots import word

    if width != 3:
        return dict(
            best=best,
            checked=len(rows),
            excluded=excluded,
            ties=[r for r in rows if r[1] == best[0]],
        )
    witness = word([words[i] for i in best[1]])
    assert sum(map(len, witness["prefix"])) + witness["bills"][-1][0] == best[0]
    return dict(words=words, rows=rows, best=best, witness=witness)


def orbits():
    p = o.p
    seq = [p.matching(p.dyck(t)) for t in p.trees(11)]
    mid = [t for t in seq if p.loops(t, seq[0]) == 6]
    ids = {v: i for i, v in enumerate(mid)}
    nxt = [ids[tuple((v[j - 1] + 1) % 22 for j in range(22))] for v in mid]
    todo = set(range(len(mid)))

    @cache
    def solve(n, h):
        graph = [sum(1 << j for j in range(n) if (j - i) % n in h) for i in range(n)]

        @cache
        def rec(x):
            if not x:
                return ()
            v = x & -x
            i = v.bit_length() - 1
            return max(rec(x ^ v), (i, *rec(x & ~graph[i] ^ v)), key=len)

        return rec((1 << n) - 1)

    rows = Counter()
    groups = []
    while todo:
        i = min(todo)
        group = []
        while i in todo:
            todo.remove(i)
            group.append(i)
            i = nxt[i]
        h = tuple(j for j, x in enumerate(group) if p.loops(mid[x], mid[group[0]]) == 1)
        n = len(group)
        rows[n, h, solve(n, h)] += 1
        groups.append((group, h, len(solve(n, h))))

    # Rotation transports one cross edge along the diagonal. Pair
    # orbits of equal length whose internal maxima exceed one orbit.
    @cache
    def maxima(n, h, size):
        out = []

        def rec(left, s):
            if s.bit_count() == size:
                out.append(s)
                return
            while left.bit_count() + s.bit_count() >= size:
                v = left & -left
                left -= v
                j = v.bit_length() - 1
                rec(left & ~sum(1 << ((j + k) % n) for k in h), s | v)

        rec((1 << n) - 1, 0)
        return out

    cuts = []
    examined = 0
    for i, (g, h, m) in enumerate(groups):
        n = len(g)
        for j in range(i + 1, min(i + 61, len(groups))):
            q, e, u = groups[j]
            if len(q) != n:
                continue
            edges = [k for k, y in enumerate(q) if p.loops(mid[y], mid[g[0]]) == 1]
            if not edges:
                continue
            examined += 1

            def fits():
                for x in maxima(n, h, m):
                    block = 0
                    for k in edges:
                        block |= ((x << k) | (x >> (n - k))) & ((1 << n) - 1)
                    if any(not block & y for y in maxima(n, e, u)):
                        return True
                return False

            if not fits():
                assert all(
                    p.loops(mid[g[t]], mid[q[(t + k) % n]]) == 1
                    for t in range(n)
                    for k in edges
                )
                cuts.append([i, j, g, q, edges, m, u])

    match = matching(len(groups), cuts)
    from .common import get as prev

    earlier = prev("knots")["cycles"]["cuts"]
    assert len(earlier) == 438 and all(r in cuts for r in earlier)
    return dict(
        match=match,
        edges=[r[:2] for r in cuts],
        bound=sum((n - len(v)) * r for (n, h, v), r in rows.items()),
        orbits=sorted(rows.items()),
        cuts=[r for r in cuts if tuple(r[:2]) in match],
        examined=examined,
    )


def run(times, inputs):
    panel = old("knots")["words"]
    prefix = panel["prefix"]
    cycles = orbits()
    adj = {}
    for i, j in cycles["edges"]:
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    triangles = sorted(
        [i, j, k]
        for i in adj
        for j in adj[i]
        if j > i
        for k in adj[i] & adj[j]
        if k > j
    )

    def certificate(order):
        groups = []
        indep = []
        for i in order:
            if all(j not in adj[i] for j in indep):
                indep.append(i)
            for g in groups:
                if all(j in adj[i] for j in g):
                    g.append(i)
                    break
            else:
                groups.append([i])
        return groups, indep

    from random import Random

    orders = [
        sorted(adj),
        sorted(adj, reverse=True),
        sorted(adj, key=lambda j: len(adj[j])),
        sorted(adj, key=lambda j: -len(adj[j])),
    ]
    for i in range(24):
        seq = sorted(adj)
        Random(33000 + i).shuffle(seq)
        orders.append(seq)
    opts = [certificate(r) for r in orders]
    cliques = min((q for q, s in opts), key=len)
    separated = max((s for q, s in opts), key=len)
    assert sum(map(len, cliques)) == len(adj) == len(set(sum(cliques, [])))
    return dict(
        words=[menu(prefix, w) for w in (2, 4)],
        cycles=cycles,
        triangles=len(triangles),
        cliques=cliques,
        independent=separated,
    )


def matching(n, edges):
    # Edmonds alternating forest, contracting odd cycles inside a BFS.
    graph = [[] for i in range(n)]
    for i, j, *_ in edges:
        graph[i].append(j)
        graph[j].append(i)
    mate = [-1] * n

    def augment(root):
        parent = [-1] * n
        base = list(range(n))
        outer = {root}
        queue = [root]

        def chain(x):
            while True:
                x = base[x]
                yield x
                if mate[x] < 0:
                    break
                x = parent[mate[x]]

        def mark(x, y, a):
            while base[x] != a:
                flower.update((base[x], base[mate[x]]))
                parent[x] = y
                y = mate[x]
                x = parent[y]

        for x in queue:
            for y in graph[x]:
                if base[x] == base[y] or mate[x] == y:
                    continue
                if y in outer:
                    path = set(chain(x))
                    a = next(z for z in chain(y) if z in path)
                    flower = set()
                    mark(x, y, a)
                    mark(y, x, a)
                    for i, b in enumerate(base):
                        if b in flower:
                            base[i] = a
                            if i not in outer:
                                outer.add(i)
                                queue.append(i)
                elif parent[y] == -1:
                    parent[y] = x
                    if mate[y] < 0:
                        while y != -1:
                            u = parent[y]
                            mate[u], mate[y], y = y, u, mate[u]
                        return
                    outer.add(mate[y])
                    queue.append(mate[y])

    for i in range(n):
        if mate[i] < 0:
            augment(i)
    assert all(j == -1 or mate[j] == i and j in graph[i] for i, j in enumerate(mate))
    return [(i, j) for i, j in enumerate(mate) if i < j]
