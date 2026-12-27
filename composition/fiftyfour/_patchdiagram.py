"""Exact response diagrams for joint RDIC patches in one source component."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import prod

from ._patchpaint import evaluator
from ._rdic import packed


class Tree:
    def __init__(self):
        self.var = []
        self.edges = []
        self.leaves = {}
        self.nodes = {}
        self.options = []
        self.rep = {}
        self.count = {}
        self.local = {}
        self.cheapest = {}

    def leaf(self, x):
        key = type(x), x
        if key not in self.leaves:
            self.leaves[key] = len(self.var)
            self.var.append(-1)
            self.edges.append(x)
        return self.leaves[key]

    def fork(self, i, sides):
        sides = tuple(sides)
        if all(j == sides[0] for j in sides):
            return sides[0]
        assert len(sides) == len(self.options[i]) + 1
        assert all(self.var[a] < i for a in sides)
        key = i, sides
        if key not in self.nodes:
            self.nodes[key] = len(self.var)
            self.var.append(i)
            self.edges.append(sides)
        return self.nodes[key]

    def apply(self, f, *args):
        @cache
        def walk(v):
            i = max(self.var[j] for j in v)
            if i < 0:
                return self.leaf(f(*(self.edges[j] for j in v)))
            return self.fork(
                i,
                (
                    walk(tuple(self.edges[j][k] if self.var[j] == i else j for j in v))
                    for k in range(len(self.options[i]) + 1)
                ),
            )

        r = walk(args)
        walk.cache_clear()
        return r

    def axis(self, groups, trial):
        i = len(self.options)
        self.options.append(tuple(t[0] for t in groups))
        for t in groups:
            key = t[0]
            self.rep[key] = (i, self.options[i].index(key) + 1)
            self.count[key] = len(t)
            self.local[key] = min((trial.trials[j][3][0], j) for j in t)
            self.cheapest[key] = sum(
                trial.trials[j][3][0] == self.local[key][0] for j in t
            )
        return i

    def coefficients(self, roots):
        @cache
        def expand(j):
            i = self.var[j]
            if i < 0:
                return {(): self.edges[j]} if self.edges[j] else {}
            h, *others = self.edges[j]
            b = expand(h)
            answer = b.copy()
            for item, child in zip(self.options[i], others, strict=True):
                if child == h:
                    continue
                z = expand(child)
                for q, v in z.items():
                    t = v - b.get(q, 0)
                    if t:
                        answer[(*q, item)] = t
                for q, v in b.items():
                    if q not in z:
                        answer[(*q, item)] = -v
            return answer

        result = Counter()
        for u in roots:
            result.update(expand(u))
        expand.cache_clear()
        return {k: v for k, v in result.items() if v}

    def clause(self, ids):
        j = self.leaf(1)
        for k in ids:
            i, t = self.rep[k]
            j = self.fork(
                i,
                [
                    j if t == w else self.leaf(0)
                    for w in range(1 + len(self.options[i]))
                ],
            )
        return j

    def combined(self, nodes):
        r = self.leaf(0)
        for j in nodes:
            r = self.apply(max, r, j)
        return r

    def changed(self, j):
        if self.var[j] < 0:
            return () if self.edges[j] else None
        for i, k in enumerate(self.edges[j]):
            if k == self.leaf(0):
                continue
            u = self.changed(k)
            if u is not None:
                return (*u, self.options[self.var[j]][i - 1]) if i else u

    def contract(self, roots):
        # For each site compare the list test with a logical OR of
        # all individually conflicting incoming patches at that site.
        pairs = set()
        below = []
        above = []
        for j in roots:
            c = self.coefficients([j])
            assert all(len(q) >= 2 for q in c)
            P = [q for q, w in c.items() if len(q) == 2]
            assert all(c[q] == 1 for q in P)
            pairs.update(P)
            r = self.combined(self.clause(q) for q in P)
            if r != j:
                b = self.apply(lambda x, y: int(x and not y), j, r)
                a = self.apply(lambda x, y: int(y and not x), j, r)
                if b != self.leaf(0):
                    below.append(self.changed(b))
                if a != self.leaf(0):
                    above.append(self.changed(a))
        return pairs, below, above


def diagrams(v, palette=None):
    if palette is None:
        palette = {}
    hubs = defaultdict(list)
    for i, (a, *_) in enumerate(v.trials):
        hubs[a].append(i)
    D = Tree()
    zero = D.leaf(0)
    # Anything outside a patch's forward cone emits a constant set.
    visible = set().union(*(v.cone[u] for u in hubs))
    fixed = {
        a: frozenset().union(*(g for u, g in t.items() if u not in visible))
        for a, t in v.sent.items()
    }
    incoming = {a: D.leaf(fixed[a]) for a in v.snap}
    checks = []
    costs = []
    widths = []
    for a, (gs, _, col, B, old) in v.snap.items():
        if a not in visible:
            continue
        r = incoming[a]
        dest = sorted({y for y, *_ in v.edges[a]})

        def packets(U, a=a, dest=dest):
            send = v.send(a, U)
            return tuple(frozenset(send[x] - fixed[x]) for x in dest)

        if v.bad[a] not in palette:
            palette[v.bad[a]] = evaluator(v.bad[a])
        paint = palette[v.bad[a]]

        def normal(g, old=old, B=B, packets=packets, paint=paint):
            U, b = paint(tuple(sorted(g)))
            return b - old, len(U) - len(B), packets(U)

        R = D.apply(normal, r)
        if a in hubs:
            classes = defaultdict(list)
            for k in hubs[a]:
                new = packed(gs, col | dict(v.trials[k][1]))
                assert len(new) == len(B)
                classes[packets(new)].append(k)
            j = D.axis(classes.values(), v)
            fail = D.apply(lambda g, base=frozenset(gs): int(g != base), r)
            test = D.fork(j, [zero] + [fail] * len(classes))
            if test != zero:
                checks.append(test)
            # If installed, emit the prescribed packet even on a would-be
            # refusal. Its input test is a separate constraint above.
            R = D.fork(j, [R] + [D.leaf((0, 0, t)) for t in classes])
        b = D.apply(lambda x: x[0], R)
        w = D.apply(lambda x: x[1], R)
        if b != zero:
            costs.append(b)
        if w != zero:
            widths.append(w)
        for i, y in enumerate(dest):
            u = D.apply(lambda t, i=i: t[2][i], R)
            incoming[y] = D.apply(frozenset.union, incoming[y], u)
    return D, checks, costs, widths


def measure(v, replay):
    D, checks, costs, widths = replay
    forbidden, below, above = D.contract(checks)
    b = D.coefficients(costs)
    w = D.coefficients(widths)
    for x in (b, w):
        assert () not in x

    def clean(q):
        return all(s not in forbidden for s in combinations(q, 2))

    def signs(t):
        result = Counter()
        masks = Counter()
        examples = {}
        for q, a in t.items():
            n = len(q)
            if n < 2 or not clean(q):
                continue
            price = prod(D.count[x] for x in q)
            result[n, a] += price
            if n > 2 and all(u not in t for u in combinations(q, 2)):
                masks[n] += price
                examples.setdefault(("hidden", n), q)
            examples.setdefault((n, a), q)
        return sorted(result.items()), sorted(masks.items()), examples

    return {
        "size": [len(v.trials), len(D.rep), len(D.var)],
        "pairs": len(forbidden),
        "under": below,
        "over": above,
        "bill": signs(b),
        "width": signs(w),
    }
