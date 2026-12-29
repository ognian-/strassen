from itertools import product
from unittest import TestCase

from composition.lvii_pilot.gln.recognition import (
    Field,
    all_groups,
    char,
    densities,
    descends,
    equalities,
    label,
    mul,
    powers,
)


class TestRecognition(TestCase):
    def test_bad_trace(self):
        for p in (7, 19, 31, 43, 67, 79):
            F = Field(p)
            for a in range(2, p - 1):
                g = label(F, a)
                row = F.sample(a)
                if equalities(char(*g)) != descends(g):
                    self.assertEqual(row[2], row[4])
                    self.assertEqual(row[6], -row[7])
                    self.assertNotEqual(row[8], row[10])
                    return
        self.fail("no first-divisor collision")

    def test_examples(self):
        for p in (5, 7):
            F = Field(p)
            row = F.sample(2)
            v = list(powers(label(F, 2), p, row[5:8], 6))
            for e in (2, 3):
                self.assertEqual(v[e - 1][-1], Field(p, e).sample(2)[8:])
            self.assertEqual(len(set(v[5][1])), 1)

    def test_density(self):
        g = all_groups()
        self.assertEqual(len(g[-1]), 36)
        self.assertEqual(sum(r["subgroups"] for r in densities()), len(g))
        identity = (0, 0, 1, 1)
        for u, v, w in product(g[-1], repeat=3):
            self.assertEqual(mul(u, mul(v, w)), mul(mul(u, v), w))
            self.assertEqual(mul(identity, u), u)
        self.assertEqual(sum(descends(u)[0] for u in g[-1] if u[3] == 1), 12)
        self.assertEqual(sum(descends(u)[1] for u in g[-1]), 1)
        self.assertEqual(sum(descends(u)[2] for u in g[-1]), 6)
