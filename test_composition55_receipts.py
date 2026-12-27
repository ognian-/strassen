"""Audit signed cash-in, complete programs and mixed-rule fee boundaries."""

from fractions import Fraction
from unittest import TestCase

from composition.fiftyfour._warmplans import source
from composition.fiftyfour.common import past
from composition.fiftythree._warm import scan


class TestReceipts(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = past(55, "receipts")["rules"]
        cls.game = source()[0]

    def test_programs(self):
        # Strip the receipt ordinals. Replay the original logical programs,
        # then correct their prices on actual positive and negative branches.
        bit = self.game[0][1]
        self.assertEqual(bit, 512)
        for label, count in zip(
            ("fixed", "drop", "groups", "full"), (13, 41, 90, 668), strict=True
        ):
            plans = self.rules[label]["plans"]
            self.assertEqual(len(plans), count)
            for m, n, f, V, word in plans:
                ((_, marks, edits, M, U), tree) = scan(
                    self.game, [x % 4096 if x > 0 else x for x in word]
                )
                self.assertEqual((marks, edits), (m, n))
                marks_at = dict(M)
                actions = {p: (u, e) for p, _, _, _, u, e in U}
                scope = 0
                heights = {}
                codes = [x for x in word if x > 0]
                for code, (p, (_, used, x, collision, k)) in zip(
                    codes, tree.items(), strict=True
                ):
                    path = [p[:i] for i in range(len(p)) if p[:i] in tree]
                    warm = tree[path[-1]][-1] if path else 1
                    extra = (x // 512 + (x // 256 % 2) * 2) | k
                    cost = (
                        x.bit_count()
                        + bool(extra)
                        + (extra & ~warm).bit_count()
                        + marks_at.get(p, 0).bit_count()
                    )
                    mask, edits = actions.get(p, (0, 0))
                    scope |= mask
                    ri = mask & 1
                    wi = mask >> 1 & 1
                    slot = code // 4096
                    if slot:
                        self.assertTrue(
                            len(path) == 3
                            and tree[path[2]][3]
                            and collision
                            and x & used
                        )
                        y = tree[path[slot - 1]][2]
                        self.assertIn(x | y, (x, y))
                        self.assertNotEqual(x, y)
                        if x & y == x:
                            self.assertFalse((x ^ y) & (bit | (bit >> 1)))
                        adjusted = (x ^ y).bit_count()
                        self.assertLess(adjusted, x.bit_count())
                        cost += adjusted - x.bit_count()
                        scope |= 8 if slot == 3 else 24
                    step = (cost, ri, wi, edits - ri - wi, int(bool(slot)))
                    if path:
                        step = tuple(
                            i + j for i, j in zip(step, heights[path[-1]], strict=True)
                        )
                    heights[p] = step
                self.assertEqual(scope, f)
                H = set(heights.values())
                out = sorted(
                    list(q)
                    for q in H
                    if all(
                        q == z or any(x > y for x, y in zip(q, z, strict=True))
                        for z in H
                    )
                )
                self.assertEqual(out, V)

    def test_address(self):
        for label, i, start, old, target, bill in [
            ("full", 303, 528, 262, 406, 21),
            ("drop", 3, 784, 784, 768, 18),
        ]:
            word = self.rules[label]["plans"][i][-1]
            (height, *_), T = scan(self.game, [x % 4096 if x > 0 else x for x in word])
            self.assertEqual((T[()][2], height), (start, bill))
            payouts = []
            for x, (p, v) in zip((u for u in word if u > 0), T.items(), strict=True):
                if x >= 4096:
                    prefixes = [p[:j] for j in range(len(p)) if p[:j] in T]
                    self.assertEqual(
                        (T[prefixes[x // 4096 - 1]][2], v[2]), (old, target)
                    )
                    payouts.append(p)
            self.assertEqual(
                payouts,
                [(1, 1, 1), (1, 1, 2), (1, 2, 2)]
                if label == "full"
                else [(2, 1, 3, -1), (2, 1, 3, -2)],
            )

    def prices(self, label, m, r, w, p, t=0, h=0):
        valid = [
            (e, s)
            for a, e, s, Z, _ in self.rules[label]["plans"]
            if a <= m
            and all(b + i * r + j * w + k * p + u * t + h <= 18 for b, i, j, k, u in Z)
        ]
        return [
            min((e for e, s in valid if c(s)), default=None)
            for c in (
                lambda s: True,
                lambda s: s < 16,
                lambda s: (s & 7).bit_count() <= 1,
            )
        ]

    def test_edges(self):
        tiny = Fraction(1, 1000)
        for r, w, p in ((tiny, 6 + tiny, 20), (1, 9, 0), (1, 7, 1)):
            self.assertEqual(self.prices("full", 2, r, w, p), [7, None, None])
        for r, w, t, h in (
            (0, 9, 0, 0),
            (1, 6, 0, 0),
            (1 + tiny, 7, 0, 0),
            (1, 9 + tiny, 0, 0),
            (1, 7, tiny, 0),
            (1, 7, 0, tiny),
        ):
            n, a, f = self.prices("full", 2, r, w, 0, t, h)
            self.assertIn(n, [a, f])
        self.assertEqual(self.prices("full", 2, 2, 4, 1), [4, 5, 4])
        self.assertEqual(self.prices("full", 2, 1, 5, 0), [4, 4, 5])
        self.assertEqual(self.prices("full", 4, 0, 1, 0, 0, 1), [1, 2, 1])
        half = Fraction(1, 2)
        for m, w, n in ((1, 0, 6), (2, 0, 5), (3, 2, 5)):
            self.assertEqual(
                self.prices("drop", m, 1 + half, w, 0, half), [n, n + 2, None]
            )
            a, b, _ = self.prices("drop", m, 1 + half, w, 0, half + tiny)
            self.assertEqual(a, b)
