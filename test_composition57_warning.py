"""Replay each service at the supplied physical walls. Date arrays start at zero."""

import unittest
from collections import Counter

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftysix import itinerary
from composition.fortyseven.common import past


class TestNotification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = itinerary.setup(8)[3]
        cls.a = past(57, "warning")
        cls.b = past(57, "adaptive")

    def record(self, w):
        self.assertTrue(all(0 <= j < 15 for j in w))
        walk = list(itinerary.walk(8, self.rows, w))
        self.assertLessEqual(max(q[0] for q in walk), 13)
        return [q[1] for q in walk]

    def good(self, item, loss=None):
        w, k = item
        H = self.record(w)
        self.assertEqual(len(k), len(set(k)))
        self.assertNotIn(loss, k)
        self.assertEqual(hermite_normal_form(Matrix([H[j] for j in k]).T), eye(30))

    def test_calendar(self):
        for j, entry in enumerate(self.a["known"]):
            self.assertEqual(len(entry[0]), 33)
            self.good(entry, j)
        self.assertEqual(self.a["last"][0][:32], self.a["known"][-1][0][:32])
        self.assertEqual(len(self.a["last"][0]), 34)
        self.good(self.a["last"], 32)
        for t, panel in enumerate(self.a["notification"]):
            self.good(panel["whole"])
            self.assertEqual(len(panel["lost"]), [26, 32][t])
            for j, entry in enumerate(panel["lost"]):
                n = j + 1 - t
                self.assertEqual(entry[0][:n], panel["whole"][0][:n])
                self.good(entry, j)

    def test_adaptive(self):
        base = self.b["no_loss"]
        self.good(base)
        for j, item in enumerate(self.b["forks"]):
            self.assertEqual(item[0][: j + 1], base[0][: j + 1])
            self.good(item, j)
            self.assertLessEqual(len(item[0]), 34)
        self.assertEqual(self.b["lost27"][0][-1], "complete")
        for w, index, col in self.b["lost27"][1]:
            self.assertEqual(index % 3, 0)
            H = self.record(w)
            self.assertTrue(any(x % 3 for x in col))
            self.assertTrue(
                all(x % 3 == 0 for x in Matrix(H[:26] + H[27:]) * Matrix(col))
            )

    def test_price(self):
        a, b = self.a, self.a["binary"]
        self.assertEqual(b["protected"], 0)
        self.assertEqual(b["pairs"], [8436336, 28])
        self.assertEqual(b["delay_binary"], 32)
        for group in (a, b):
            self.assertEqual(group["representatives"], sum(group["hist"]))
        self.assertEqual([x["representatives"] for x in (a, b)], [89946, 94731])
        self.assertEqual((b["purchases"][-1], a["purchases"][-1]), (49, 48))
        self.good(a["ordinary"])
        H = self.record(a["robust"])
        for j in range(len(H)):
            self.assertEqual(hermite_normal_form(Matrix(H[:j] + H[j + 1 :]).T), eye(30))
        quotes = past(57, "readprices")
        self.assertEqual(
            [quotes[k]["plans"][0][2] for k in ("existing", "lean", "protected")],
            [60, 48, 32],
        )
        for name, w in (("protected", a["robust"]), ("lean", a["purchases"][0])):
            H = self.record(w)
            _, _, fee, used, repeats = quotes[name]["plans"][0]
            dates = Counter(used + repeats)
            self.assertEqual(sum(dates.values()), fee)
            for k in used:
                A = Matrix([H[i] for i in used if i != k or dates[i] > 1])
                self.assertEqual(hermite_normal_form(A.T), eye(30))
