from unittest import TestCase

from composition.fiftyseven import onechoice as o
from composition.fortyseven.common import past


class SignedPrices(TestCase):
    def test_graph(self):
        record = past(57, "onechoice")
        names = past(57, "exits")["singles"]
        cases = record["cases"]
        self.assertEqual(len(names), 65)
        self.assertEqual([q["x"] for q in cases], names)
        self.assertEqual(record["records"], 42139371)
        self.assertEqual(len(record["changed"]), 13)
        self.assertEqual(max(sum(r["sizes"]) for r in cases), 3283617)
        for q, (x, k, u, _) in zip(cases, o.tariffs(names), strict=True):
            self.assertEqual([q["half"], q["unit"]], [k, u])
            self.assertEqual(q["cut"][-1][2], q["cut"][-1][3])
            self.assertGreaterEqual(3 * q["cut"][-1][-1], 368 * u)
            self.assertLessEqual(q["cut"][-1][-1], 124 * u)
            if x == 722459:
                self.assertEqual(q["graph"][:4], [33872, 134529, 12436, 48292])

    def test_tariffs(self):
        old = o.values(o.board())
        self.assertEqual(len(old), 630)
        for x, _, u, d in o.tariffs(past(57, "exits")["singles"]):
            self.assertEqual(len(dict(d)), len(d))
            values = list(map(int, o.menu(old, u, d).split()))
            self.assertEqual(values[:2], [64, u])
            self.assertEqual(len(values), 632)
            if x == 3897:
                self.assertEqual((old[266], values[268]), (0, 8))
            self.assertLess(max(map(abs, values)), 50_000)
