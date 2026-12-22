"""Finite-domain backward table for two prescribed insertions at a fixed cover."""

from .fold import initial, replay, ok, BITS
from functools import cache


def exact(x, y, spare, limit=25000, split=False, order=(), learn=None, reverse=False):
    groups = initial(x, y) + [[] for _ in range(spare)]
    if split:
        assert spare
        i = next(i for i, g in enumerate(groups) if {391, 422} <= set(g))
        groups[i] = [v for v in groups[i] if v != 422]
        groups[-1] = [422]
    if order:
        groups = [groups[j] for j in order] + [
            g for j, g in enumerate(groups) if j not in order
        ]
    ids = {v: j for j, g in enumerate(groups) for v in g}
    letters = [[x], [y], BITS, BITS, []]

    @cache
    def domain(p):
        return tuple(j for j, g in enumerate(groups) if ok(tuple(sorted(set(g) | p))))

    @cache
    def legal(q):
        if not ok(tuple(sorted({v for v, k in q}))):
            return False
        for e in BITS:
            child = frozenset((v | e, k + 1) for v, k in q if e in letters[k])
            if child and (
                not domain(frozenset(v for v, k in child)) or not legal(child)
            ):
                return False
        return True

    states = [frozenset((v, 0) for v in g) for g in groups]
    edges = {}
    incoming = [set() for _ in groups]

    def causes(i, p):
        # Trace one actual derivation per arrived item back to the
        # literal starts. The retained assignments force these items.
        result = set()
        for v, k in sorted(p):
            if k == 0:
                continue
            for j, e in sorted(incoming[i]):
                if e not in letters[k - 1]:
                    continue
                q = next(
                    ((w, h) for w, h in sorted(states[j]) if h + 1 == k and w | e == v),
                    None,
                )
                if q is not None:
                    result.add((j, e))
                    result.update(causes(j, [q]))
                    break
            else:
                raise AssertionError((i, v, k))
        return result

    from collections import defaultdict

    index = defaultdict(list)

    def remember(L):
        for edge in L:
            index[edge].append(L)

    if learn is not None:
        for L in learn:
            remember(L)
    count = [0, 0]

    def add(i, p, changes):
        if p <= states[i]:
            return True
        t = states[i] | p
        if not legal(t):
            if learn is not None and len(learn) < 15000:
                # The obstruction is monotone. Keep a deletion-minimal
                # arrival set, then one physical derivation of each item.
                for v in sorted(t):
                    if not legal(t - {v}):
                        t = t - {v}
            failure.update(causes(i, t))
            if learn is not None and len(learn) < 15000:
                L = tuple(sorted((k, edges[k]) for k in failure))
                if L not in learn:
                    learn[L] = [i, sorted(t)]
                    remember(L)
            return False
        changes.append((i, states[i]))
        states[i] = t
        for e in BITS:
            if (i, e) in edges:
                if not add(
                    edges[i, e],
                    frozenset((v | e, k + 1) for v, k in p if e in letters[k]),
                    changes,
                ):
                    return False
        return True

    # Fixed order on the earliest incomplete phase. Each failed choice
    # is undone including all recursively forced consequences.
    visits = 0
    dead = []
    failure = set()
    jumps = 0
    import sys

    sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))

    def dfs(k, i, j):
        nonlocal visits, jumps
        if visits >= limit:
            return False
        visits += 1
        while k < 4:
            if i >= len(groups):
                k, i, j = k + 1, 0, 0
                continue
            if j >= len(letters[k]):
                i, j = i + 1, 0
                continue
            e = letters[k][j]
            if (i, e) not in edges and any(t == k for v, t in states[i]):
                break
            j += 1
        if k == 4:
            return True
        p = frozenset((v | e, t + 1) for v, t in states[i] if e in letters[t])
        marks = frozenset(v for v, t in p)
        targets = sorted(
            domain(marks),
            key=lambda target: (
                target not in {ids[v] for v in marks},
                len(marks - set(groups[target])),
                target,
            ),
        )
        # Missing destinations are ruled out by the literal starts
        # and this source packet even if all later items are forgotten.
        reason = causes(i, {(v, t) for v, t in states[i] if e in letters[t]})
        for target in reversed(targets) if reverse else targets:
            incoming[target].add((i, e))
            failure.clear()
            changes = []
            edges[i, e] = target
            for L in index[(i, e), target]:
                count[0] += 1
                if all(edges.get(k) == v for k, v in L):
                    count[1] += 1
                    failure.update(k for k, v in L)
                    break
            if not failure and add(target, p, changes) and dfs(k, i, j + 1):
                return True
            for pos, h in reversed(changes):
                states[pos] = h
            incoming[target].remove((i, e))
            del edges[i, e]
            if visits >= limit:
                return False
            if (i, e) not in failure:
                jumps += 1
                return False
            reason.update(failure - {(i, e)})
        failure.clear()
        failure.update(reason)
        if len(dead) < 6:
            dead.append([k, i, e, sorted(p), targets])
        return False

    ans = dfs(0, 0, 0)
    if ans:
        go = [[edges.get((i, b), 0) for b in BITS] for i in range(len(groups))]
        assert replay(x, y, groups, go) == [sorted({v for v, t in s}) for s in states]
    return dict(
        **(dict(cache=count, learned=len(learn)) if learn is not None else {}),
        jumps=jumps,
        visits=visits,
        stopped=visits >= limit,
        failed=dead,
        proof=[groups, go] if ans else None,
    )
