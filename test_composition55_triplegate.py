import json
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive._thirdmark import engine
from composition.fiftyfive.triplegate import score


class ThreeMarks(TestCase):
    @classmethod
    def setUpClass(cls):
        _, f = engine()
        cls.get = staticmethod(f)
        cls.panel = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/triplegate.json").read_text()
        )

    def test_two_edits_on_repeated_mark(self):
        cases = self.get(128, 2, 2)
        points = score(((8, 7), (0, 8), (7, 8)), cases, (92, 0, 46), 1, (1, 0, 0))
        self.assertEqual([x for x, v in points[-1]], [624, 623, 623, 623, 624])
        for (u, v, w), _, _, _, _ in cases:
            self.assertEqual(u, w)
        self.assertFalse(self.get(128, 3, 2))

    def test_aggregate(self):
        for x, traces, classes, cases in self.panel["distinct"]:
            if x in (70, 71):
                self.assertEqual(
                    sum(v for (d, g, _), v in cases if d == 3 and g == "47"), 6
                )
            else:
                self.assertTrue(all(d >= 4 for (d, _, _), v in cases))

    def test_equal_tariff(self):
        for x in (70, 71):
            for h in (47, 48):
                # Compute sharing directly from traces and marked input bits.
                traces = self.get(x, 3, 2)
                winner = []
                for (u, v, w), price, c, _, _ in traces:
                    self.assertEqual(u[0], v[0])
                    self.assertEqual(v[0], w[0])
                    self.assertEqual((x >> u[0]) & 1, 1)
                    self.assertEqual((257 >> u[0]) & 1, 0)
                    winner.append(price + 3 * h)
                self.assertEqual(min(winner), 446 + 3 * h)
                self.assertEqual(
                    min(z for z, tr in zip(winner, traces) if tr[0][0][0] == 6),
                    493 + 3 * h,
                )
