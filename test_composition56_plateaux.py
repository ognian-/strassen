"""Independent checks for route costs, row signs, quotient layers and arrows."""

import json
import unittest
from itertools import product

from sympy import Matrix

from composition.campaign56 import ARCHIVE
from composition.fiftyfive.ulamrank import smith
from composition.fiftysix import plateaux
from composition.lvi_pilot import quotients


class Plateaux(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ARCHIVE / "plateaux.json").read_text())

    def test_pilot(self):
        a = self.data["census"][0]
        controls = quotients.run()
        for i, j, z, t, u in a["trips"][0]["pairs"]:
            name = "".join(chr(64 + k) for k in (i, j))
            self.assertEqual(a["profiles"][z], controls["pairs"][name])
            self.assertEqual(
                [len(t), len(u)],
                [len(controls["routes"]["4"][name][k]) for k in ("open", "closed")],
            )

    def test_proper_multiple(self):
        # Directly count survivors modulo 4 for each pair without Smith reduction.
        a = self.data["census"][1]
        for i, j, z, t, u in a["trips"][-1]["pairs"]:
            V = [a["rows"][q - 1][-1] for q in (i, j)]
            count = sum(
                all((x * b + y * c) % 4 == 0 for x, y in V)
                for b, c in product(range(4), repeat=2)
            )
            self.assertEqual(count, 2 ** plateaux.length(a["profiles"][z], 2, 2))
        self.assertEqual(
            a["extra_kills"],
            [[2, i, j, 1, 2] for i, j in [(1, 4), (1, 5), (2, 4), (4, 5)]],
        )

    def test_all_physical_slots(self):
        for a in self.data["census"]:
            m = a["m"]
            G, _f, _T, X, entries, _code = plateaux.setup(m)
            for panel in a["trips"]:
                for i, j, z, t, u in panel["pairs"]:
                    for word in (t, u):
                        p = list(range(2 * m))
                        visible = set()
                        for letter in word:
                            k = ord(letter) - 97
                            p[k : k + 2] = reversed(p[k : k + 2])
                            inv = sum(x > y for h, y in enumerate(p) for x in p[:h])
                            self.assertLessEqual(inv, panel["cap"])
                            # Read the opposite clock directly, including its sign.
                            window = (p + p)[(k + 1 + m) % (2 * m) :][:m]
                            value = X[sum(1 << l for l in window)]
                            visible.add(value)
                            visible.add(tuple(-v for v in value))
                        self.assertIn(entries[i - 1][2], visible)
                        self.assertIn(entries[j - 1][2], visible)
                    self.assertEqual(p, list(range(2 * m)))
                    if (
                        m < 7
                        or i * j % 107 == 0
                        or i in (1, 19, 56)
                        and j in (2, 25, 57)
                    ):
                        actual = G.col_join(Matrix([entries[v - 1][2] for v in (i, j)]))
                        self.assertEqual(smith(actual), a["profiles"][z])

    def test_shear(self):
        self.assertEqual(plateaux.arrow_test(2, 2, 2, 2), [4, 2, 1])
        for e, f, b, counts in self.data["arrows"]:
            self.assertEqual(counts.index(1), min(e, f))
        for n, levels in self.data["shift"]:
            self.assertEqual(levels, list(range(n + 1)) + [n])
