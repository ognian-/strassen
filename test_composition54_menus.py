"""Exhaustive small readout controls and independent integer left inverses."""

from functools import cache
from random import Random
from unittest import TestCase

import numpy as np

from composition.fiftyfour import _paritytuples as pr
from composition.fiftyfour import _tuplereads as tr
from composition.fiftyfour import _wirelists as wl
from composition.fiftyfour._angular import linear
from composition.fiftyfour._compass import BOARDS
from composition.fiftyfour._fieldprice import code, direct, huffman
from composition.fiftyfour.common import past
from composition.fiftyfour.jointparity import charts


def exact(F, masks):
    @cache
    def rec(S):
        if len(S) <= 1:
            return 0
        best = len(S)
        for a in masks:
            Y = tuple(x for x in S if (x & a).bit_count() % 2)
            if not Y or len(Y) == len(S):
                continue
            N = tuple(x for x in S if x not in Y)
            best = min(best, 1 + max(rec(Y), rec(N)))
        return best

    return rec(tuple(F))


def unique(codes):
    v = max(length for _, length in codes)
    z = [(i << (v - n), (i + 1) << (v - n)) for i, n in codes]
    z.sort()
    return all(z[j][0] >= z[j - 1][1] for j in range(1, len(z)))


class Readout(TestCase):
    def test_trees(self):
        rng = Random(34454)
        keys = [
            (m, tuple(rng.sample(range(1 << (5 * m)), q)))
            for m in (1, 2, 3)
            for q in range(2, 10)
        ]
        A, _, _ = pr.output(keys, [])
        U, _ = tr.policy_map(keys)
        for m, F in keys:
            P = [a << (5 * j) for j in range(m) for a in range(1, 32)]
            self.assertEqual(A[m, F]["depth"], exact(F, P))
            self.assertEqual(U[m, F][2], exact(F, [1 << i for i in range(5 * m)]))
            valid = []
            for h in range(1 << (5 * m)):
                if len({x & h for x in F}) != len(F):
                    continue
                if valid and valid[0].bit_count() > h.bit_count():
                    valid.clear()
                if not valid or h.bit_count() == valid[0].bit_count():
                    valid.append(h)
            self.assertEqual(list(U[m, F][0]), valid)

    def test_kernel_count(self):
        rng = Random(9951)
        keys = [(2, tuple(rng.sample(range(1024), q))) for q in (4, 8, 19)]
        U, _, _ = pr.output(keys, [])
        groups = [(r, k[0]) for r in range(6) for b, k in linear(r)]
        self.assertEqual(len(groups), 374)
        for m, F in keys:
            D = pr.differences(F)
            best = 10
            count = 0
            for a, x in groups:
                H = {v >> 5 for v in D if x >> (v & 31) & 1}
                for b, y in groups:
                    if a + b > best:
                        break
                    if any(y >> v & 1 for v in H):
                        continue
                    if a + b < best:
                        best = a + b
                        count = 0
                    count += 1
            self.assertEqual((best, count), (U[m, F]["fixed"], U[m, F]["ties"]))

    def test_complements(self):
        rng = Random(4401)
        # Standard first two bits. Every complementary subspace comes
        # from a map on the other three coordinates, here just 4^3 choices.
        for _ in range(150):
            blocked = {1, 2, 3} | set(rng.sample(range(4, 32), rng.randrange(29)))
            good = []
            for t in range(64):
                K = [(4 << j) ^ (t >> (2 * j) & 3) for j in range(3)]
                if not pr.span(K) & blocked:
                    good.append(pr.span(K))
            A, _P = charts(5, [1, 2], blocked)
            if good:
                self.assertIn(pr.span(A), good)
            else:
                self.assertIsNone(A)

    def test_aggregate(self):
        a, b = past(54, "localparity"), past(54, "jointparity")
        self.assertEqual(len(a["installs"]), 63)
        self.assertEqual(len(b["certificates"]), 39)
        self.assertEqual(
            sum(bool(x["complement_refusal"]) for x in b["certificates"]), 4
        )
        self.assertEqual(sum(v for (m, k, d), v in a["excess"] if d == 0), 11523)
        savings = []
        for u, v in zip(a["installs"], b["prices"], strict=True):
            self.assertEqual(u[:4], v[:4])
            B = b["certificates"][v[4]]
            self.assertEqual(v[-1], len(B["masks"]))
            self.assertEqual(v[-1] + len(B["kernel_basis"]), 5 * v[2])
            self.assertGreaterEqual(u[-1]["fixed"], v[-1])
            savings.append(u[-1]["fixed"] - v[-1])
        self.assertEqual((sum(z > 0 for z in savings), max(savings)), (24, 4))

    def test_grounded(self):
        rng = Random(531090)
        for m in (2, 4, 9, 16):
            for _ in range(25):
                P = rng.sample(range(m + 1), m + 1)
                A = {
                    i: tuple(sorted((P[i], P[rng.randrange(i)])))
                    for i in range(1, m + 1)
                }
                F = sorted(rng.sample(range(1, m + 1), rng.randint(1, m)))
                M = np.zeros((m + 1, len(F)), dtype=int)
                L = np.zeros((len(F), m + 1), dtype=int)
                D = wl.inverse(F, A, m)
                for j, i in enumerate(F):
                    x, y = A[i]
                    M[x, j] = -1
                    M[y, j] = 1
                    sign, h = D[i]
                    L[j] = [sign * (h >> k & 1) for k in range(m + 1)]
                self.assertTrue(np.array_equal(L[:, 1:] @ M[1:], np.eye(len(F))))
        with self.assertRaises(AssertionError):
            wl.inverse([0, 1, 2], {0: (0, 1), 1: (1, 2), 2: (0, 2)}, 2)
        r = past(54, "wirelists")
        self.assertEqual(r["strict"], 11)
        self.assertEqual(sum(v["colours"] > v["list"] for v in r["menus"]), 11)

    def test_codes(self):
        rng = Random(51144)
        for n in range(1, 257):
            A = [code(i, n) for i in range(n)]
            self.assertTrue(unique(A))
            p = (n - 1).bit_length()
            self.assertEqual(sum(z[1] for z in A), n * p - (2**p - n))
            B = huffman({i: rng.randrange(1, 1000) for i in range(n)})
            self.assertTrue(unique(B.values()))
            self.assertEqual(sum(2 ** (-k) for a, k in B.values()), 1)
        for b in BOARDS:
            for o in (1, 2, 3):
                F = tr.publics(b, 32, 0, o)
                for (n, p, z), X in F.items():
                    if len(X) > 1:
                        H = [direct(b, o, p[-1] if p else 1, w) for w in X]
                        self.assertTrue(unique(H))
        a = past(54, "fieldprice")
        self.assertEqual(sum(x[-1] > 0 for x in a["reuse"]), 123)
        for *_, r in a["cells"]:
            n, w, o, d, s, p, *_ = r
            self.assertGreaterEqual(o + p, w)
            self.assertGreaterEqual(min(d, s), p)
