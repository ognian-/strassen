"""Physical gate predicates, causal updates, and exact residual query trees."""

from collections import defaultdict
from functools import cache

from ..fortysix.compiler import graph, model, plan
from .common import old, past


class Gates:
    def __init__(self):
        # A cache belongs to one instance, including its physical inputs.
        self.solve = cache(self.solve)
        self.bill = cache(self.bill)
        self.beliefs = cache(self.beliefs)
        p = plan(past(45, "third")["cases"][1874][1:])
        self.ops, self.full, _, users = model(p, 0)
        self.width = max(self.ops).bit_length()
        seed = past(50, "eml")["start"][0]
        self.seed = seed
        _, L, E, V = graph(p)
        nodes = list(seed)
        seen = set(nodes)
        self.ready = {}
        self.good = {}
        self.edges = []
        self.live = {}
        self.value = {}
        for x in nodes:
            value = V(x)[2]
            assert value < 999
            self.value[x] = value
            self.live[x] = len(L(x))
            self.ready[x] = sum(1 << j for j, y in E(x))
            self.good[x] = {}

            # Separate validation of operand availability, storage and
            # optimality. A visible light need not be an optimal choice.
            def live(z):
                return sum(not b & z and bool(u & (z | 1)) for b, u in users.items())

            assert self.live[x] == live(x) <= 17
            eligible = {
                j: x ^ (1 << j)
                for j, b in self.ops.items()
                if x >> j & 1 and not x & b and live(x ^ (1 << j)) <= 17
            }
            assert eligible == dict(E(x))
            for i, y in E(x):
                if V(y)[2] == 999:
                    continue
                if V(y)[2] + sum(max(0, len(L(x)) - k) for k in (14, 15)) == value:
                    self.good[x][i] = y
                self.edges.append((x, i, y))
                if y not in seen:
                    nodes.append(y)
                    seen.add(y)
            assert not x or self.good[x]
        self.nodes = nodes
        self.blocks = [tuple(z[0]) for z in old("eml")]
        self.histories = []
        self.sizes = []
        H = [(i, (), x) for i, x in enumerate(seed)]
        for B in self.blocks:
            H = [(s, (*w, j), y) for s, w, x in H for j, y in E(x) if V(y)[2] < 999]
            Y = sorted({y for s, w, y in H})
            self.sizes.append([len(Y), len(H)])
            assert tuple(Y[:7]) == B
            self.histories.append([(s, w, B.index(x)) for s, w, x in H if x in B])
        self.ports = tuple(
            sorted(
                {
                    i
                    for B in self.blocks
                    for i in self.ops
                    if self.mask(B, i) not in (0, 127)
                }
            )
        )

    def bit(self, x, i):
        return self.ready[x] >> i & 1

    def mask(self, B, i):
        return sum(self.bit(x, i) << j for j, x in enumerate(B))

    def beliefs(self, B):
        common = set.intersection(*(set(self.good[x]) for x in B))
        moves = []
        for i in sorted(common):
            nxt = tuple(self.good[x][i] for x in B)
            assert len(set(nxt)) == len(B)
            moves.append((i, nxt))
        cuts = []
        for i in sorted(self.ops):
            a = tuple(x for x in B if self.bit(x, i))
            if a and len(a) < len(B):
                cuts.append((i, a, tuple(x for x in B if not self.bit(x, i))))
        return moves, cuts

    def solve(self, B, budget):
        """Minimize the sum at the given worst depth, including slack in siblings."""
        if len(B) == 1:
            return 0, ()
        if len(B) > 1 << budget:
            return None
        moves, cuts = self.beliefs(B)
        rows = []
        for i, C in moves:
            if z := self.solve(C, budget):
                rows.append((z[0], ("do", i, z[1])))
        for i, A, C in cuts:
            if (r := self.solve(A, budget - 1)) and (s := self.solve(C, budget - 1)):
                rows.append((r[0] + s[0] + len(B), ("ask", i, r[1], s[1])))
        return min(rows, default=None)

    def bill(self, groups, proof=False):
        for d in range(7):
            rows = [self.solve(C, d) for C in groups]
            if all(rows):
                out = (d, sum(z[0] for z in rows))
                if proof:
                    paths = []
                    for C, (_, t) in zip(groups, rows, strict=True):
                        for x in C:
                            h = t
                            y = x
                            labels = []
                            queries = []
                            while h:
                                op, i, *kids = h
                                if op == "ask":
                                    queries.append(i)
                                    h = kids[1 - self.bit(y, i)]
                                else:
                                    assert op == "do"
                                    y = self.good[y][i]
                                    labels.append(i)
                                    h = kids[0]
                            paths.append([x, queries, labels])
                    assert (
                        max(len(q) for x, q, w in paths),
                        sum(len(q) for x, q, w in paths),
                    ) == out
                    return (*out, rows, paths)
                return out
        raise AssertionError(groups)

    def partition(self, B, ports):
        masks = defaultdict(list)
        for x in B:
            masks[tuple(self.bit(x, i) for i in ports)].append(x)
        return tuple(sorted(tuple(v) for v in masks.values()))

    def update(self, ports):
        """State-independent action labels. Return the complete next-value relation."""
        mask = sum(1 << i for i in ports)
        D = defaultdict(dict)
        for x, i, y in self.edges:
            D[(self.ready[x] & mask, i)].setdefault(self.ready[y] & mask, (x, y))
        return D

    def split(self, B, a):
        return tuple(
            sorted(
                tuple(x for j, x in enumerate(B) if a >> j & 1 == v)
                for v in range(2)
                if any(a >> j & 1 == v for j in range(len(B)))
            )
        )
