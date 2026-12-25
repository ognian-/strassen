from fractions import Fraction as Q
from itertools import combinations, permutations
from unittest import TestCase

from composition.fiftyfour import _live, boxmenu, corrections
from composition.fiftyfour.common import past


class ProgramTests(TestCase):
    def test_graph(self):
        parents = [set(), set(), {0}, {1}, {1, 2}, {2, 3, 4}]
        end = {5}
        w = [8, 3, 7, 9, 10, 1]
        orders = []
        for t in permutations(range(len(w))):
            if all(t.index(i) > t.index(j) for i, p in enumerate(parents) for j in p):
                zs = [sum(w[j] for j in X) for X in _live.boundaries(parents, end, t)]
                orders.append((max(zs), dict(zip(t, zs)), t))
        m = min(q[0] for q in orders)
        for v in range(len(w)):
            for a, b in permutations(set(range(len(w))) - {v}, 2):
                allowed = [
                    d[v] for _, d, t in orders if t.index(a) < t.index(v) < t.index(b)
                ]
                h, A, *_ = _live.cut(parents, end, w, v, [a], [b])
                if allowed:
                    self.assertEqual(h, min(allowed))
                else:
                    self.assertIsNone(A)
        bad, reasons = _live.trial(parents, end, w, m - 1)
        self.assertIsNone(bad)
        self.assertTrue(_live.impossible(parents, reasons))
        good, _ = _live.trial(parents, end, w, m)
        self.assertIn(tuple(good), [t for k, _, t in orders if k == m])

    def test_actual(self):
        data = past(54, "livecuts")
        self.assertEqual(len(data["rows"]), 46)
        self.assertEqual(
            data["joint_large_small"][0][3],
            [[2595, 89], [2596, 84], [2604, 82], [2970, 78]],
        )
        self.assertEqual(data["joint_large_small"][3][3][-1], [3573, 137])
        self.assertEqual(
            past(54, "projection")["terminal_splits"],
            [[[3, 1], [2, 0]], [[4, 0], [0, 2]]],
        )

    def test_mixed(self):
        data = past(54, "corrections")
        self.assertEqual(data["distinct_shifts"], 65)
        for i, k, (l, h) in data["transitions"]:
            self.assertEqual(h - l, 1)
            for x in (l, h):
                a, v, w = Q(i, 32), Q(x, 1 << 40), Q(k, 32)
                u = 1 + v
                delta = (1 + u**2 * (u**2 - 1)) ** 2 - 1
                H = (1 + 4 * delta) ** 0.5
                d = (
                    (4 + (2 * (H + u * w) * a * v + (a * v) ** 2) / delta) ** 0.5 - 2
                ) / 20
                self.assertEqual(d < a * v / u, x == h)
        for q, (x, c) in data["two_edits"]:
            self.assertGreater(Q(c[0]), 0)
            a, v, w = Q(q[0], 32), Q(q[1], 1024), Q(q[2], 32)
            self.assertEqual([x, c], corrections.nearest(a, v, w))

    def test_physical(self):
        B = {"row": [(0, (1, 10, 6)), (0, (9, 1, 1)), (2, (0, 7, 4))]}
        for h in combinations(range(3), 2):
            expected = sorted((b, tuple(sorted(v[j] for j in h))) for b, v in B["row"])
            actual = [boxmenu.reload(B, ("row", h), i) for i in range(4)]
            self.assertEqual(actual, [*expected, None])
        prices = [0] * boxmenu.WIDTH
        prices[:5] = [3, 0, 1, 1, 0]
        M = boxmenu.antichain([1 | 2, 1 | 4 | 8, 2 | 4 | 16, 2 | 16])
        target = boxmenu.panel(M, prices)
        c = min(
            (k, sum(prices[i] for i in t), t)
            for k in range(6)
            for t in combinations(range(5), k)
            if all(any(v >> j & 1 for j in t) for v in M)
        )
        self.assertEqual(
            c, (target["minimum"], target["exceptions"], tuple(target["addresses"]))
        )

    def test_erased(self):
        data = past(54, "boxmenu")
        self.assertEqual(data["rows"][-1]["first"], data["rows"][-2]["first"])
        self.assertEqual([len(s["exceptional"][0]) for s in data["rows"][1:]], [8, 24])
        self.assertEqual(
            [s["unrestricted_first"]["minimum"] for s in data["rows"]], [4, 10, 11]
        )
        self.assertEqual(data["both"]["storage"], 4787411)
        self.assertEqual(
            [sum(a["visits"] for a in b["bills"]) for b in data["policies"]],
            [27986, 27962],
        )
