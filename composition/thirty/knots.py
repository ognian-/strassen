"""Finite two-stage correction and eleven-pair middle trees."""

from collections import Counter
from functools import cache

from ..twentyeight import adaptive as a
from ..twentyeight import odd as o
from ..twentysix.knots import matrix
from .common import old


def word(prefix):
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
    return dict(
        bound=sum((n - len(v)) * r for (n, h, v), r in rows.items()),
        orbits=sorted(rows.items()),
    )


def run(times, inputs):
    panel = old("knots")["words"]
    prefix = panel["prefix"]
    results = []
    for i in range(3):
        for w, _ in a.suff(4):
            if len(w) > 2:
                continue
            q = prefix[:i] + [w] + prefix[i + 1 :]
            r = word(q)
            results.append(
                [
                    q,
                    r["states"],
                    r["fixed"] if r["fixed"] < 99 else None,
                    [[t if t < 99 else None, n] for t, n in r["bills"]],
                    sum(map(len, q)) + r["bills"][-1][0]
                    if r["bills"][-1][0] < 99
                    else None,
                ]
            )
    return dict(words=results, cycles=orbits())
