"""Finite two-stage correction and eleven-pair middle trees."""

from collections import Counter
from functools import cache

from ..twentyeight import adaptive as a
from ..twentyeight import odd as o
from ..twentysix.knots import matrix
from .common import old


def word():
    prefix = old("adaptive")["words"][:3]
    X = sorted({x for _, x in a.histories(4)})
    words, ks = zip(*a.suff(4))
    table = [a.observe(x, ks) for x in X]
    assert len(set(map(tuple, table))) == len(X)

    @cache
    def split(c, s, i):
        opts = {table[j][i] for j in c + s}
        if c:
            opts.add(-1)
        return tuple(
            sorted(
                {
                    (
                        tuple(j for j in c if table[j][i] == v),
                        tuple(
                            sorted(
                                [j for j in s if table[j][i] == v]
                                + [j for j in c if table[j][i] != v]
                            )
                        ),
                    )
                    for v in opts
                }
            )
        )

    @cache
    def last(c, s):
        if len(c + s) <= 1:
            return 0
        if c:
            return 99
        return min(
            (
                len(w)
                for i, w in enumerate(words)
                if len({table[j][i] for j in s}) == len(s)
            ),
            default=99,
        )

    states = {(tuple(range(len(X))), ())}
    for w in prefix:
        i = ks.index(matrix(w))
        states = {z for c, s in states for z in split(c, s, i)}
    opt = Counter()
    rules = []
    maxfixed = Counter()
    for c, s in sorted(states):
        if len(c + s) <= 1:
            continue
        offers = []
        for i, w in enumerate(words):
            fee = len(w) + max(last(*child) for child in split(c, s, i))
            maxfixed[i] = max(maxfixed[i], fee)
            offers.append((fee, i))
        h, i = min(offers)
        opt[h] += 1
        rules.append([c, s, words[i], h])
    return dict(
        histories=len(X),
        states=len(states),
        prefix=prefix,
        bills=sorted(opt.items()),
        fixed=min(maxfixed.values()),
        rules=rules,
    )


def tree():
    p = o.p
    seq = [p.matching(p.dyck(t)) for t in p.trees(11)]
    mid = [t for t in seq if p.loops(t, seq[0]) == 6]
    n = len(mid)
    stars = [sum(v[j] == (j + 1) % 22 for v in mid) for j in range(22)]
    assert len(set(stars)) == 1 and n == 19404
    ids = {v: i for i, v in enumerate(mid)}
    # Rotation by one point interlaces the old non-crossing matching.
    nxt = [ids[tuple((v[j - 1] + 1) % 22 for j in range(22))] for v in mid]
    assert all(p.loops(v, mid[j]) == 1 for v, j in zip(mid, nxt))
    cycles = Counter()
    todo = set(range(n))
    while todo:
        i = min(todo)
        h = 0
        while i in todo:
            todo.remove(i)
            i = nxt[i]
            h += 1
        cycles[h] += 1
    parent = [-1] * n
    q = [0]
    todo = set(range(1, n))
    for i in q:
        if not todo:
            break
        for j in sorted(todo):
            if p.loops(mid[i], mid[j]) == 1:
                todo.remove(j)
                parent[j] = i
                q.append(j)
    assert len(q) == n
    children = [[] for i in q]
    for j in range(1, n):
        children[parent[j]].append(j)
    order = []

    def dfs(i):
        order.append(i)
        for j in children[i]:
            dfs(j)

    dfs(0)
    for shift in range(n):
        flow = [0] * n
        for i, j in enumerate(order):
            flow[j] = 1 if (i + shift) % n < n // 2 else -1
        for j in reversed(order[1:]):
            flow[parent[j]] += flow[j]
        assert flow[0] == 0
        if all(flow[1:]):
            break
    assert all(flow[1:])
    return dict(
        middle=n,
        star=stars[0],
        cycles=sorted(cycles.items()),
        lower=sum((i + 1) // 2 * v for i, v in cycles.items()),
        upper=n - stars[0],
        tree=parent,
        shift=shift,
        cuts=sorted(Counter(flow[1:]).items()),
    )


def run(times, inputs):
    return dict(words=word(), middle=tree())
