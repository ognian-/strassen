"""Independent colour and centre checks including actual eligible copies."""

import functools
import operator
from collections import Counter
from itertools import combinations, pairwise
from random import Random
from unittest import TestCase

from composition.fiftyfour import _angular as ax
from composition.fiftyfour._compass import board
from composition.fiftyfour.common import past


def allowed(o, r, i):
    return {
        j
        for j in range(1, 33)
        if (not o or i <= j) and board("square").radius(i, j) == r
    }


def bounded(G, T):
    for k in range(len(G) + 1):
        for group in combinations(G, k):
            if all(not e <= set(group) for e in T):
                yield group


class Upper(TestCase):
    def test_graph(self):
        D = past(54, "centreprice")
        for letter, o in (("ordered", True), ("jump", False)):
            for mode, data in D[letter].items():
                groups = data["parts"]
                self.assertEqual(
                    sorted(functools.reduce(operator.iadd, groups, [])),
                    list(range(1, 33)),
                )
                for r, proof in enumerate(data["upper"], 1):
                    R = [set(), *[allowed(o, r, i) for i in range(1, 33)]]
                    for H, p in zip(groups, proof, strict=True):
                        if mode == "arbitrary":
                            for i, k in combinations(H, 2):
                                if R[i] & R[k]:
                                    self.assertNotEqual(i in p, k in p)
                        if mode == "interval":
                            parent = dict(p)
                            for i in H:
                                self.assertIn(parent[i], [0, *H])
                                v = i
                                for _ in range(len(H)):
                                    if v:
                                        v = parent[v]
                                self.assertFalse(v)
                            for j in range(1, 33):
                                U = sorted(i for i in H if j in R[i])
                                for a, b in pairwise(U):
                                    self.assertTrue(parent[a] == b or parent[b] == a)

    def test_colour_common(self):
        rng = Random(54111)
        D = past(54, "centreprice")
        for k, o in (("ordered", True), ("jump", False)):
            t = D[k]["common"]
            for r, proof in enumerate(t["upper"], 1):
                for H, p in zip(t["parts"], proof, strict=True):
                    rows = {h: allowed(o, r, h) for h in H}
                    for _ in range(4):
                        W = {i: rng.randint(0, 21) for i in range(1, 33)}
                        bound = max(sum(W[i] for i in R) for R in rows.values())
                        palettes = {}
                        for j, h in reversed(p):
                            U = {
                                a
                                for R in rows.values()
                                if j in R
                                for a in R
                                if a in palettes
                            }
                            self.assertTrue((U | {j}) <= rows[h])
                            used = set().union(*(palettes[a] for a in U))
                            palettes[j] = set(sorted(set(range(bound)) - used)[: W[j]])
                        self.assertEqual(set(palettes), set().union(*rows.values()))
                        for R in rows.values():
                            self.assertEqual(
                                len(set().union(*(palettes[j] for j in R))),
                                sum(W[j] for j in R),
                            )

    def test_colour_intervals(self):
        rng = Random(20154)
        for k, o in (("ordered", True), ("jump", False)):
            t = past(54, "centreprice")[k]["interval"]
            for r, proof in enumerate(t["upper"], 1):
                for H, p in zip(t["parts"], proof, strict=True):
                    depths = {}
                    for i in H:
                        z = i
                        while z:
                            depths[i] = depths.get(i, 0) + 1
                            z = dict(p)[z]
                    U = []
                    for j in range(1, 33):
                        S = {i for i in H if j in allowed(o, r, i)}
                        for _ in range(8):
                            a, b = sorted(rng.sample(range(1, 33), 2))
                            D = S & set(range(a, b + 1))
                            if D:
                                U.append(D)
                    q = max(Counter(i for D in U for i in D).values(), default=0)
                    colours = {i: set() for i in H}
                    for D in sorted(U, key=lambda V: min(depths[i] for i in V)):
                        free = set(range(q)) - set().union(*(colours[i] for i in D))
                        self.assertTrue(free)
                        v = min(free)
                        for i in D:
                            colours[i].add(v)


class Lower(TestCase):
    def test_cliques(self):
        rng = Random(5501)
        for _ in range(60):
            n = rng.randrange(2, 10)
            R = [rng.randrange(1 << n) for i in range(n)]
            G = ax.incidence(R, (1 << n) - 1)
            possible = {
                t
                for t in range(1, 1 << n)
                if all(G[i] & t == t for i in range(n) if t >> i & 1)
            }
            self.assertEqual(
                set(ax.cliques(G)),
                {
                    q
                    for q in possible
                    if not any(a != q and a & q == q for a in possible)
                },
            )

    def test_specific_clique(self):
        T = past(54, "centreprice")["jump"]["common"]["lower"]
        r, H, Q = T["example"]
        W = [set()] + [allowed(False, r, i) for i in range(1, 33)]
        for a, b in combinations(Q, 2):
            self.assertTrue(any({a, b} <= W[h] for h in H))
        self.assertFalse(any(set(Q) <= u for u in W))
        self.assertEqual(T["disjoint"], [29, 29, 3, 0])

    def test_restrictions(self):
        for o in (False, True):
            for mode in ("common", "interval", "arbitrary"):
                for h, (r, u, v, w) in ax.triples(o, mode).items():
                    i, j, k = ax.rep([h])[0]
                    if mode == "common":
                        P = [set(ax.rep([x])[0]) for x in ax.rows(o)[r - 1]]
                        self.assertFalse(any({u, v, w} <= z for z in P))
                        for a, b in combinations((u, v, w), 2):
                            self.assertTrue(any({a, b} <= P[x - 1] for x in (i, j, k)))
                    else:
                        P = ax.rows(o)[r - 1]
                        for x, y, z in [(i, j, u), (j, k, v), (i, k, w)]:
                            self.assertTrue(P[x - 1] & P[y - 1] & (1 << (z - 1)))
                        if mode == "interval":
                            self.assertFalse(P[j - 1] & (1 << (w - 1)))

    def test_small_colours(self):
        rng = Random(6142)
        for _ in range(65):
            T = list(combinations(range(8), 3))
            edges = [set(e) for e in rng.sample(T, rng.randrange(1, len(T) + 1))]
            safe = list(map(set, bounded(range(8), edges)))
            F = [ax.mask(e) for e in edges]
            if any(set(range(8)) - a in safe for a in safe):
                with self.assertRaises(AssertionError):
                    ax.refuse(F, 2)
            else:
                self.assertTrue(ax.refuse(F, 2)["nodes"])
