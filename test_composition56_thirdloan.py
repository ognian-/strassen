"""Cross-check local permutations with the old column-ideal verifier."""

import unittest

from composition.fiftyfour import _legalorders as earlier
from composition.fiftyfour import _signed as s
from composition.fiftysix import thirdloan as t


class TestExtra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.k, _, cls.h, cls.debt, cls.v, cls.params = next(
            q for q in t.cases() if q[0] == 539
        )
        cls.trial = t.audit(cls.k, cls.h, cls.debt, cls.v, cls.params)
        cls.m, cls.legal, _ = t.walks(cls.k, cls.h, cls.debt, cls.v, cls.params, True)

    def test_external(self):
        g, _ = earlier.graph(
            [self.m[x] for x in "DCAaBbcd"],
            (self.k, self.h | {770323}, list(self.debt.elements())),
            self.params[2],
        )
        self.assertEqual([int(g[z], 16) for z in ("all", "allowed")], [420, 176])
        self.assertEqual(g["classes"], [hex(len(self.legal))])
        self.assertEqual(
            s.column(self.m["C"][-1]), s.column(self.params[2][self.k][-1])
        )
        self.assertEqual(s.ledger([self.m[x] for x in "DCcd"]), {})
        for x, y in zip(self.trial["route"], self.trial["route"][1:]):
            self.assertIn(y, self.legal)
            idx = [j for j in range(len(x)) if x[j] != y[j]]
            self.assertEqual(idx, [idx[0], idx[0] + 1])

    def test_read(self):
        for x in self.legal:
            for j in range(7):
                if x[j : j + 2] != "AB":
                    continue
                y = x[:j] + "BA" + x[j + 2 :]
                if y in self.legal:
                    self.assertNotEqual(self.legal[x][3][2], self.legal[y][3][2])
        self.assertEqual(
            [g[3] for g in self.trial["groups"]], [1, 1, 1, 0, 1, 2, 3, 3, 1]
        )

    def test_excursions(self):
        root = self.legal["DCAaBbcd"][1]
        q = []
        for x in "ABC":
            _, n, a, b, c = self.m[x]
            q.extend([(self.k, n, a, b, c), (self.k, 1, c, a, b)])
        stats, _ = earlier.graph(q, root, self.params[2])
        sol = self.trial["journeys"]
        self.assertEqual(stats["classes"], [hex(sol["size"])])
        self.assertEqual(self.trial["matches"], [2, 6, 2, 6, 2, 6])
        self.assertEqual(sol["routes"][0][1], [0, 4, 12, 12, 8, 12])
        self.assertEqual(sol["routes"][4][1], [0, -1, -1, -1, -1, -1])
        for end, path in sol["free"].items():
            for word in path:
                h, d = set(root[1]), t.Counter(root[2])
                for x in word:
                    h, d = earlier.transition(h, d, *q["AaBbCc".index(x)][1:])
                    self.assertFalse(
                        h.issuperset(s.sides(self.params[2][self.k])[0])
                        and not set(map(s.column, h)).intersection(
                            map(s.column, s.sides(self.params[2][self.k])[1])
                        )
                    )
                self.assertEqual((self.k, h, tuple(sorted(d.elements()))), root)
            self.assertEqual(path[-1], end)

    def test_coarse_debt(self):
        D = {w for w in self.legal if w[:2] in {"Aa", "Bb", "DC"}}
        self.assertEqual(len(D), 72)
        self.assertEqual(sorted(len(g) for g in t.classes(D)), [15, 15, 42])
        root = self.trial["separations"][0]
        self.assertEqual(root["pairs"], [])
        for x in "Aa":
            for y in "BbDCcd":
                self.assertTrue(
                    any(x + y in w and w.replace(x + y, y + x) in D for w in D)
                )
        exact = self.trial["separations"][1]
        self.assertEqual([len(exact["components"]), exact["values"]], [4, 2])
