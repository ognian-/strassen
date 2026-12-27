"""Independent finite-ring and projective checks on the future branch response."""

from collections import Counter, defaultdict
from itertools import combinations, pairwise, permutations, product
from math import comb
from random import Random
from unittest import TestCase

import numpy as np
from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyfour._insertions import (
    brute_score,
    contact,
    equal_price,
    future,
    score,
)
from composition.fiftyfour.branchdecision import evaluations
from composition.fortyseven.common import past


def lattice(points, mod):
    # The preimage of the mixed characteristic image, in the integers.
    n = len(points)
    v = Matrix(n, n, lambda i, j: points[i] ** j)
    return tuple(hermite_normal_form(v.row_join(mod * eye(n))))


class Insertions(TestCase):
    def test_weighted_length(self):
        r = Random(154913)
        for q in (2, 3, 4, 7):
            for m in range(1, 9):
                a = r.sample(range(q**5), m)
                w = r.choices(range(6), k=m)
                self.assertEqual(score(a, q, w), brute_score(a, q, w))
        a = past(54, "branchstates")
        self.assertEqual(
            [sum(t[k] for t in a["unequal"]) for k in ("trees", "histories")],
            [882, 12470],
        )
        self.assertEqual(
            [t[0] for t in a["seven"][-1]["partitions"]], [14, 686, 4802, 4802]
        )

    def test_arbitrary_contacts_with_carry(self):
        for p, N, old, Z in (
            (2, 4, (0, 4), (1, 8, 12)),
            (3, 3, (0, 3), (6, 12, 2)),
            (2, 5, (2, 6, 16), (4, 8, 10)),
        ):
            mod = p**N
            buckets = defaultdict(list)
            for x in range(old[0] % p, mod, p):
                if x in (*old, *Z):
                    continue
                a = (*old, x)
                v = (*a, *Z)
                row = tuple(contact(i, j, p) for i, j in combinations(v, 2))
                readings = tuple(lattice((*a, z), mod) for z in Z)
                buckets[row].append((a, readings))
            for B in buckets.values():
                L = future(B[0][0], Z, p, N, anchors=len(old))
                C = Counter(R for _, R in B)
                self.assertEqual(
                    (len(B), len(C), set(C.values())),
                    (L["histories"], L["states"], {L["block"]}),
                )
                self.assertEqual({len(set(c)) for c in C}, {L["addresses"]})

    def test_two_successive_senders(self):
        X = [15 + 25 * i for i in range(25)]
        Y = [20 + 25 * i for i in range(25)]
        P = (0, 5, 10)
        C, D, E = set(), set(), set()
        for S, T in ((X, Y), (Y, X)):
            for x in S:
                C.add(lattice((*P, x), 625))
                row = tuple(lattice((*P, x, y), 625) for y in T)
                D.add(row)
                E.update(row)
        self.assertEqual([len(s) for s in (C, D, E)], [10, 50, 250])
        b = equal_price(5, 4, 1, 3, 1, 2, 2)
        self.assertEqual([b["joint"], b["online"]], [len(E), len(D) * 25])
        a = past(54, "branchaddresses")["panels"][1]
        self.assertEqual(
            (a["first_immediate"], a["first_reusable"], a["joint"], a["separate"]),
            (10, 50, 250, 1250),
        )
        c = past(54, "branchmemory")
        self.assertEqual([c["experiments"], c["menus"]], [178, 1350])
        self.assertEqual([x["block_log"] for x in c["tails"][-3:]], [10, 7, 7])

    def test_angle(self):
        def projector(c):
            A = evaluations(c)
            return A @ np.linalg.pinv(A)

        P = projector(0)
        for c in (1, 2, 3, 4):
            t = 9 * c * c / 175
            r = np.linalg.svd(projector(c) - P, compute_uv=False)
            np.testing.assert_allclose(r[:2] ** 2, [t / (1 + t)] * 2, atol=2e-12)
            self.assertLess(float(r[2]), 1e-12)
        self.assertEqual(past(54, "branchdecision")["choices"], [1, 1, 5])


def det(a, b, c):
    x, y, z = a
    u, v, w = b
    i, j, k = c
    return (x * (v * k - w * j) - y * (u * k - w * i) + z * (u * j - v * i)) % 7


def possible(shape, p, a):
    # Explicit quadratic coefficients in descending order. With one
    # required zero take its second root at any point, including infinity.
    points = []
    extra = []
    start = 0
    for m, t in shape:
        v = [a[i] for i in p[start : start + m]]
        edges = list(pairwise(v))
        if t == 3:
            edges.append((v[0], v[-1]))
        if t in (1, 2):
            extra.append(v[0])
        if t == 2:
            extra.append(v[-1])
        points.extend((1, -x - y, x * y) for x, y in edges)
        start += m
    if not all(det(*u) for u in combinations(points, 3)):
        return False
    options = [[(0, 1, -x)] + [(1, -x - y, x * y) for y in range(7)] for x in extra]
    if len(points) + len(extra) < 7:
        free = (
            [(0, 0, 1)]
            + [(0, 1, j) for j in range(7)]
            + [(1, i, j) for i, j in product(range(7), repeat=2)]
        )
        options.extend([free] * (7 - len(points) - len(extra)))

    def search(j):
        if j == len(options):
            return True
        for t in options[j]:
            if all(det(t, x, y) for x, y in combinations(points, 2)):
                points.append(t)
                ok = search(j + 1)
                points.pop()
                if ok:
                    return True
        return False

    return search(0)


class SlopePrices(TestCase):
    def test_cycle(self):
        a = past(54, "branchcycles")
        self.assertEqual(
            [a[k]["failures"] for k in ("linear", "cycle", "exchange")], [577, 0, 174]
        )
        t = past(54, "branchjumps")
        self.assertEqual(
            t["orders"]["minimum_uncovered_and_covers_through_identity"][-1][1:],
            [0, 3232],
        )
        self.assertEqual(t["orders"]["witness"], [[0, 2, 4]])
        for i, j in ((1, 2), (3, 4), (5, 0)):
            self.assertEqual(((i + j) * 6 - i * j) % 7, 2)

    def test_installations(self):
        a = past(54, "branchmenus")
        self.assertEqual([b["sets"] for b in a["minimum"]], [comb(15, 6), comb(21, 7)])
        self.assertEqual([len(b["universal"]) for b in a["minimum"]], [10, 0])
        self.assertEqual(
            [b["menu"] for b in a["prices"]], [120, 10, 5, 3, 1, 120, 10, 1]
        )
        orders = [(0, 1, *v) for v in permutations(range(2, 7))]
        for b in a["prices"]:
            self.assertEqual(len(b["layouts"]), b["menu"])
            for assignment in orders:
                self.assertTrue(
                    any(possible(s, p, assignment) for s, p in b["layouts"])
                )

    def test_seven_slope_counts(self):
        a = past(54, "branchmenus")
        orders = [(0, 1, *v) for v in permutations(range(2, 7))]
        for _, s, n in a["types"]:
            self.assertEqual(sum(possible(s, list(range(7)), v) for v in orders), n)
