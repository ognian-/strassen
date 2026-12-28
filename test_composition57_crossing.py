"""Independent witness replay for the three-service deadline."""

import unittest
from collections import Counter

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftysix import itinerary
from composition.fortyseven.common import past


class TestSwitch(unittest.TestCase):
    def test_schedule(self):
        c = past(57, "crossing")
        self.assertEqual(c["price"], [0] * 5 + [1] * 28)
        a, b, v = c["Q"], c["Z"][0], c["protected"]
        self.assertEqual(b, v[:33])
        self.assertEqual(a[:4], b[:4])
        self.assertNotEqual(a[4], b[4])
        self.assertEqual([len(a), len(b), len(v)], [32, 33, 35])
        rows = itinerary.setup(8)[3]
        for w in (a, b, v):
            path = list(itinerary.walk(8, rows, w))
            self.assertLessEqual(max(item[0] for item in path), 13)
            H = [x[1] for x in path]
            if len(w) == 32:
                self.assertEqual(abs(int(hermite_normal_form(Matrix(H).T).det())), 2)
            elif len(w) == 33:
                self.assertEqual(hermite_normal_form(Matrix(H).T), eye(30))
            else:
                for i in range(len(w)):
                    self.assertEqual(
                        hermite_normal_form(Matrix(H[:i] + H[i + 1 :]).T), eye(30)
                    )
        groups = Counter()
        for w, n in c["prefixes"]:
            self.assertEqual(len(set(w)), 5)
            groups[
                tuple(sorted(min((j - i) % 16, (i - j) % 16) for i in w for j in w))
            ] += n
        self.assertEqual(list(groups.values()), [384])
        self.assertEqual(c["excluded"][-2:], [0, "complete"])
