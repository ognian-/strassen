"""Verify the recovery words and the incompatibility by integer elimination."""

import unittest
from collections import Counter

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyseven._defect import Dual
from composition.fiftysix import highroute as hr
from composition.fiftysix._signed import setup
from composition.fortyseven.common import past


def works(rows):
    return hermite_normal_form(Matrix(rows).T) == eye(30)


class Erasures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = past(57, "erased")
        cls.B = [tuple(x) for x in cls.a["B"]]
        cls.rows = setup(8)[3]
        cls.dual = Dual(cls.B)

    def test_calendar(self):
        a = self.a
        self.assertEqual(Matrix(a["B"]) * Matrix(a["dual"]), 2 * eye(30))
        self.assertEqual(sum(r["copies"] for r in a["ends"]), 2688)
        costs = Counter()
        for j, hist in a["calendar"]:
            self.assertEqual(sum(x[1] for x in hist), 2688)
            costs.update(dict(hist))
        self.assertEqual(costs, {2: 45696, 3: 32256, 4: 4992, 5: 3072})

    def test_exact_corrections(self):
        e = self.a["ends"][0]
        for i, path, first, sizes in e["costs"]:
            self.assertIn(path[0], first)
            self.assertEqual(len(path), len(sizes))
            readings = hr.trail(e["word"] + path, self.rows, 13)[0]
            kept = [v for j, v in enumerate(self.B) if j != i]
            self.assertTrue(works(kept + readings[32:]))
            self.assertFalse(works(kept + readings[32:-1]))

    def test_deadline(self):
        for e in self.a["ends"]:
            first = e["free_start"][1]
            p, g = hr.next_step(tuple(e["order"]), first, e["height"])
            signal = self.dual.read(hr.observe(p, first, self.rows))
            self.assertEqual([signal.values[j] for j in (3, 11)], [0, 0])
            self.assertEqual(e["free_plan"], [[3, 11], None])
            self.assertIsNone(e["any_start"][1])
            plans = dict(e["free_words"])
            self.assertFalse(set(map(tuple, plans[3])) & set(map(tuple, plans[11])))
            self.assertTrue(all(any(k == first for k, _ in v) for v in plans.values()))
            if e is self.a["ends"][0]:
                for j in (3, 11):
                    valid = []
                    for i in range(15):
                        q, h = hr.next_step(p, i, g)
                        if h <= 13 and works(
                            [u for t, u in enumerate(self.B) if t != j]
                            + [
                                hr.observe(p, first, self.rows),
                                hr.observe(q, i, self.rows),
                            ]
                        ):
                            valid.append(i)
                    self.assertEqual(valid, [4] if j == 3 else [13])


class CommonSuffix(unittest.TestCase):
    def test_blind_extension(self):
        cases = past(57, "insured")["cases"]
        ends = past(57, "erased")["ends"]
        self.assertEqual(len(cases), 28)
        a = setup(8)[3]
        for j, e in enumerate(ends):
            self.assertEqual([15 - i for i in e["order"][::-1]], ends[13 - j]["order"])
            early, late = cases[2 * j : 2 * j + 2]
            self.assertEqual(early[1], late[1])
            self.assertEqual(len(late[1]), 8 if j in (2, 11) else 7)
            H = hr.trail(e["word"] + late[1], a, 13)[0]
            if j in (0, 2):
                for i in range(len(H)):
                    self.assertTrue(works(H[:i] + H[i + 1 :]))
