"""Finite two-stage correction and eleven-pair middle trees."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..twentyeight import adaptive as a
from ..twentyeight import odd as o
from ..twentysix.knots import matrix
from .common import earlier as old


def menu(prefix):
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
        pairs = [{} for _ in range(3)]
        for j, r in enumerate(t):
            q = tuple(r[i] for i in ids)
            if q in codes:
                return [None, [codes[q], j]]
            codes[q] = j
            for i in range(3):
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
            g = set.union(*(pairs[i].get(q[:i] + q[i + 1 :], set()) for i in range(3)))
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

    rows = []
    for i, j in combinations(range(3), 2):
        for u, v in product(order, repeat=2):
            q = labels[:]
            q[i], q[j] = u, v
            if q[i] == labels[i] or q[j] == labels[j]:
                continue
            rows.append([q, *solve(tuple(sorted(q)))])
    best = min((fee, q) for q, fee, _ in rows if fee)
    # Rebuild a literal two-stage policy for the winner.
    from ..thirty.knots import word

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
    used = set()
    examined = 0
    for i, (g, h, m) in enumerate(groups):
        if i in used:
            continue
        n = len(g)
        for j in range(i + 1, min(i + 30, len(groups))):
            q, e, u = groups[j]
            if j in used or len(q) != n:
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
                used.update([i, j])
                break
    return dict(
        bound=sum((n - len(v)) * r for (n, h, v), r in rows.items()),
        orbits=sorted(rows.items()),
        cuts=cuts,
        examined=examined,
    )


def run(times, inputs):
    panel = old("knots")["words"]
    prefix = panel["prefix"]
    return dict(words=menu(prefix), cycles=orbits())
