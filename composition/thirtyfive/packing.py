"""Hereditary feasibility of a bit on the longest private transcripts."""

from ..thirtythree.packing import p
from functools import cache
from .common import get


def assess(probes, v, fibre=0, expanded=False):
    a = tuple(p.old.old.first(v))
    b = tuple(sum(1 << z for z in range(3) if x & (73 << z)) for x in v)

    @cache
    def goal(i, g):
        return p.meet(g, (a, b)[i]) if g else 1

    def move(c, s, q):
        return c & q, (s & q) | (c & ~q)

    @cache
    def first(c, s):
        if goal(0, c | s):
            return 0, -1
        return min(
            (1 + max(first(*move(c, s, y))[0] for y in [q, ~q]), i)
            for i, q in enumerate(probes[6:])
            if (c | s) & q and (c | s) & ~q
        )

    @cache
    def public(c, s, stage):
        if goal(stage, c | s):
            return (0, -1) if stage else (public(c, s, 1)[0], -1)
        return min(
            (1 + max(public(*move(c, s, y), stage)[0] for y in [q, ~q]), i)
            for i, q in enumerate(probes[6:])
            if (c | s) & q and (c | s) & ~q
        )

    def walk(c, s, d):
        _, i = first(c, s) if policy == -2 else public(c, s, 0)
        if not d and policy >= 0:
            i = policy
        if i < 0:
            yield c, s, d
        else:
            q = probes[6 + i]
            for y in [q, ~q]:
                yield from walk(*move(c, s, y), d + 1)

    # Carry the latest elapsed cost for each hypothesis and fault state.
    def union(ids):
        z = {}
        for i in ids:
            c, s, d = rows[i]
            for u, clean in [(c, 1), (s, 0)]:
                while u:
                    x = u & -u
                    u -= x
                    z[x, clean] = max(d, z.get((x, clean), 0))
        return tuple(sorted((x, k, d) for (x, k), d in z.items()))

    @cache
    def search(state, B):
        if not state:
            return -1
        g = sum({x for x, k, d in state})
        if any(d > B for x, k, d in state):
            return None
        if goal(1, g):
            return -1
        if state and max(t[-1] for t in state) >= B:
            return None
        for i, q in enumerate(probes[6:]):
            if all(search(reply(state, y), B - 1) is not None for y in (q, ~q)):
                return i

    def reply(state, y):
        return tuple(
            sorted({(x, k - int(not x & y), d) for x, k, d in state if k or x & y})
        )

    def price(B):
        @cache
        def ok(ids):
            return search(union(ids), B) is not None

        cuts = []
        for i in range(len(rows)):
            if not ok((i,)):
                return dict(single=i)
            for j in range(i):
                if not ok((j, i)):
                    cuts.append([j, i])

        def split(i, left, r):
            if i == len(rows):
                return [left, r]
            for u, v in [(left, r), (r, left)]:
                if any([j, i] in cuts for j in u):
                    continue
                if ok(u + (i,)):
                    z = split(i + 1, u + (i,), v)
                    if z:
                        return z
                if not left and not r:
                    break

        parts = split(0, (), ())

        def tree(state, t):
            j = search(state, t)
            if j < 0:
                return [goal(1, sum({x for x, k, d in state}))]
            q = probes[6 + j]
            return [j, tree(reply(state, q), t - 1), tree(reply(state, ~q), t - 1)]

        return dict(
            cuts=cuts,
            parts=parts,
            trees=[tree(union(x), B) for x in parts or ()],
            tested=ok.cache_info().currsize,
        )

    result = []
    bound = public(probes[fibre], 0, 0)[0]
    for policy in [-1] if expanded else [-2, -1, *range(len(probes) - 6)]:
        rows = sorted(set(walk(probes[fibre], 0, 0)), key=lambda t: (-t[-1], t))
        if policy == -2:
            assert len(rows) == 34
        trials = []
        for B in range(max(bound, max(t[2] for t in rows)), 12):
            z = price(B)
            trials.append([1 + B, z])
            if z.get("parts"):
                break
        result.append([policy, rows, trials])
    return dict(bound=bound + 1, rows=result)


def run(times, inputs):
    work, _, extra, _ = p.old.prepare()
    return dict(**assess(*work[extra[204][1]]), control=get("packing")["reference"])
