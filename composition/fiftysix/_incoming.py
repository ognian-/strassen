"""Enumerate a sufficient scope for every historical mutable read."""

from collections import defaultdict
from functools import cache

from ..fiftyfour._patchdiagram import Tree
from ..fiftyfour._rdic import packed, paint


def scopes(v):
    hubs = defaultdict(list)
    for i, (a, *_) in enumerate(v.trials):
        hubs[a].append(i)
    D = Tree()
    incoming = {a: D.leaf(frozenset(v.sent[a][None])) for a in v.snap}
    visible = set().union(*(v.cone[u] for u in hubs))
    fixed = {
        a: frozenset().union(*(s for u, s in r.items() if u not in visible))
        for a, r in v.sent.items()
    }
    pipes = {}
    for a, (gs, _, col, B, old) in v.snap.items():
        incoming[a] = D.apply(frozenset.union, D.leaf(fixed[a]), incoming[a])
        if not v.edges[a] or a not in visible:
            continue
        targets = sorted({y for y, *_ in v.edges[a]})

        def send(B, a=a, targets=targets):
            p = v.send(a, B)
            return tuple(frozenset(p[y] - fixed[y]) for y in targets)

        def normal(g, a=a, send=send):
            return send(paint(v.bad[a], tuple(sorted(g)))[3])

        j = D.apply(normal, incoming[a])
        if a in hubs:
            classes = defaultdict(list)
            for i in hubs[a]:
                classes[send(packed(gs, col | dict(v.trials[i][1])))].append(i)
            k = D.axis(classes.values(), v)
            for ids in classes.values():
                for i in ids[1:]:
                    D.rep[i] = D.rep[ids[0]]
            j = D.fork(k, [j, *map(D.leaf, classes)])
        for i, y in enumerate(targets):
            child = D.apply(lambda p, i=i: p[i], j)
            pipes[a, y] = child
            incoming[y] = D.apply(frozenset.union, incoming[y], child)

    @cache
    def support(j):
        if D.var[j] < 0:
            return frozenset()
        return frozenset([D.var[j]]).union(*(support(q) for q in D.edges[j]))

    deps = {edge: support(j) for edge, j in pipes.items()}
    at = {a: D.rep[g[0]][0] for a, g in hubs.items() if g[0] in D.rep}
    answers = []
    pred = defaultdict(set)
    for a in v.snap:
        for b, *_ in v.edges[a]:
            pred[b].add(a)
    for a in v.snap:
        flags = {a: support(incoming[a])}
        for u in v.snap:
            if u not in v.cone[a] or u == a:
                continue
            x = set()
            for b in pred[u]:
                if b in flags:
                    x.update(flags[b])
                    if b != a and b in at:
                        x.add(at[b])
                else:
                    x.update(deps.get((b, u), ()))
            flags[u] = frozenset(x)
        answers.append(
            (len(support(incoming[a])), max(map(len, flags.values())), len(flags))
        )
    return (
        D,
        incoming,
        {
            a: tuple(D.options[k] for k in sorted(support(j)))
            for a, j in incoming.items()
        },
        answers,
    )


def answers(D, j, ids):
    choice = dict(D.rep[i] for i in ids)
    while D.var[j] >= 0:
        j = D.edges[j][choice.get(D.var[j], 0)]
    return sorted(D.edges[j])
