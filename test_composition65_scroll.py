"""Independent checks for the four terms, conormal counts and Fourier address tables."""

import json
from itertools import combinations_with_replacement
from math import gcd
from pathlib import Path
from unittest import TestCase

import numpy as np

HERE = Path(__file__).parent / "artifacts"
A = np.array([19, 7, 13, 10, 28, 22])


def table(suffix):
    return json.loads((HERE / f"campaign65/scroll{suffix}.json").read_text())


def moves(d, n):
    return np.array(
        [
            tuple(t.count(i) for i in range(n))
            for t in combinations_with_replacement(range(n), d)
        ]
    )


def readings(x, k):
    v = np.array([A * t % 33 for t in range(33) if gcd(33, t) == 1])
    y = (moves(k, len(x)) @ x)[:, None, :] + v[None, :, :]
    return (32 - y % 33)[(y // 33).sum(2) < k]


class TestScroll(TestCase):
    def test_orders(self):
        rows = table("")
        self.assertEqual(len(rows["adjacent"]), 17)
        for d, a, b, n, h in rows["adjacent"]:
            self.assertEqual(sum(a), 33 + d)
            self.assertEqual(sum(a), sum(b))
            self.assertEqual(len(readings([a, b], 1)), 0)
            self.assertEqual(readings([a, b], n).tolist().count(h), 1)
        p = np.array(rows["four"])
        self.assertEqual(len(readings(p, 1)), 4)
        for n in range(2, 13):
            self.assertEqual(len(readings(p, n)), 0)
        p[2:, :5] = np.roll(p[:2, :5], -1, axis=1)
        self.assertGreater(len(readings(p, 3)), 0)

    def test_distributed_damage(self):
        pivots = table("_pivots")
        counts = [[58, 59, 58, 59, 58], [53] * 5, [51, 50, 55, 48, 55]]
        self.assertEqual(len(pivots), len(counts))
        for (d, v, rank, hi, jets, one, two), sizes in zip(pivots, counts, strict=True):
            terms = np.vstack([moves(d - a, 5) for a in range(3)])
            score = np.zeros_like(terms)
            for i, k in enumerate([16, -8, 4, -2, 1]):
                score += k * np.roll(terms, i, axis=1)
            t = terms[(score + v >= 0).all(1)]
            zeros = t + np.roll(t, 2, axis=1)
            self.assertEqual((zeros == 0).sum(0).tolist(), sizes)
            self.assertEqual(int((zeros.min(1) == 0).sum()), rank)
            self.assertEqual(sum(sizes), rank)
            self.assertEqual(int((zeros.min(1) == 1).sum()), hi)
            self.assertEqual(jets, 600)
            if d == 18:
                self.assertEqual(one, [[0, 20]])
                self.assertEqual(two, [[sum(max(x - 54, 0) for x in sizes), 190]])

    def test_divisors(self):
        x = (np.array([0, 24, 12, 18, 15, 11]) + A * np.arange(33)[:, None]) % 33
        p = (2 * x + x[:, [4, 0, 1, 2, 3, 5]]) // 33
        self.assertEqual(set((377 - x.sum(1)) // 11 + p.sum(1)), {32})
        a = table("_modes")
        self.assertEqual(a["first"], [285, 285, 271])
        self.assertEqual({d for d, s in a["classes"]}, set(range(1, 17)) - {11})
        for d, seq in a["classes"]:
            self.assertEqual(seq, [[8, 0]])
            for j in range(6):
                indices = np.flatnonzero(p[:, j] == 2)
                self.assertGreater(len(set(d * indices % 33)), 1)
        for i, b in a["modes"]:
            self.assertEqual(x[i].sum(), 377 - 264)
            self.assertTrue(np.all(p[i] + b == 2))
        for tag, D, first, second in table("_phases"):
            x = (
                np.array([0, *tag, (391 - sum(tag)) % 33]) + A * np.arange(33)[:, None]
            ) % 33
            p = (2 * x + x[:, [4, 0, 1, 2, 3, 5]]) // 33
            self.assertEqual(set((391 - x.sum(1)) // 11 + p.sum(1)), {D})
            for k, L, s in [first, second]:
                self.assertEqual(D - sum(L), k)
                self.assertEqual(s[-1][1], 0)
                for i, r in s:
                    self.assertTrue(np.all(p[i] <= L))
            self.assertEqual({i % 3 for i, r in first[-1]}, {2})
            self.assertEqual({i % 3 for i, r in second[-1]}, {0, 1})

    def test_prior_exceptions(self):
        # Recover LXIV's 15 degree-391 labels by checking all 126 extensions directly.
        tags = set()
        for b, *_ in table("_phases"):
            v = np.array([0, *b])
            for i in range(5):
                x = np.roll(v, i)
                tags.add(tuple((x[1:] - 7 * x[0] * A[1:5]) % 33))
        old = json.loads((HERE / "campaign64/scroll_triangle.json").read_text())
        self.assertEqual(len(tags), old["extension"][-2][1])
        starts = np.array([[0, *v, (391 - sum(v)) % 33] for v in tags])
        ext = (starts[:, None, :] + moves(4, 6)).reshape(-1, 6)
        x = (ext[:, None, :] + A * np.arange(33)[:, None]) % 33
        total = x.sum(2)

        def eligible(cap):
            mask = np.zeros_like(total, bool)
            for h in range(5):
                loss = (x[:, :, :5] > np.roll(cap[:5], h)).sum(2)
                mask |= total >= 131 + 33 * loss
            return mask.reshape(len(mask), 11, 3).any(1)

        self.assertFalse(eligible([30, 24, 26, 24, 28]).any())
        m = np.zeros((3, len(x), 3), bool)
        for i, j, h, cap, r in old["ranks"]:
            self.assertEqual(r, 495)
            self.assertEqual(cap[5], 32)
            m[h] |= eligible(cap)
        zero, fwd, rev = m
        self.assertFalse((zero.sum(1) > 1).any())
        self.assertFalse((zero & np.roll(fwd, -1, axis=1)).any())
        self.assertFalse((zero & np.roll(rev, 1, axis=1)).any())

    def test_degree_nine(self):
        triples = table("_three")
        self.assertEqual(
            [(i, j) for _, i, j in triples],
            [(256, 46), (256, 47), (256, 37), (257, 39)],
        )
        checks = table("_rows")
        for family, pair, rows in checks:
            for u, defect in rows:
                self.assertEqual(defect == 0, len(u) > 3)
        table0 = table("_cover")
        self.assertEqual([r[-1][0][1] for r in table0["new"]], [270, 270, 5, 5, 0])
        matrix = np.eye(6, dtype=int) * 11
        matrix[:5, :5] = [np.roll([16, -8, 4, -2, 1], i) for i in range(5)]
        for d, indices, phases, cap, vals in table0["new"]:
            monomials, _, rows = checks[d - 1]
            self.assertIn([indices, 0], rows)
            offsets = np.array(monomials)[indices] @ matrix
            r = offsets[0] - offsets
            self.assertTrue(np.all((r - np.outer(phases, A)) % 33 == 0))
            self.assertEqual(cap, (32 - r.max(0)).tolist())
        # Last old degree-395 example. Distinct enforced phases using just one cap.
        b = np.array([0, 0, 0, 27, 27, 11])
        for t in (9, 14):
            x = (b + t * A) % 33
            self.assertEqual(x.sum(), 98)
            for i, h in enumerate((0, 6, 27, 18)):
                k = x + matrix[0] - matrix[i]
                self.assertTrue(np.all(k <= 32))
                self.assertTrue(np.all((k - b - (t + h) * A) % 33 == 0))
