"""Check both endpoints of the one-site shift and all prime powers."""

from math import log
from unittest import TestCase

import numpy as np
from sympy import factorint

from composition.lvii_pilot.gln import resolution as r


class ResolutionTest(TestCase):
    def test_sieve(self):
        for j, a in enumerate(r.lam_array(4098)):
            f = factorint(j) if j >= 2 else {}
            self.assertAlmostEqual(a, log(next(iter(f))) if len(f) == 1 else 0)

    def test_blocks(self):
        g = np.array(r.b.source(), float)
        a = r.lam_array(4400)
        xs = r.sums(a, 3970, 4234, g)
        ys = r.sums(a, 3970, 4234, g, 9)
        np.testing.assert_allclose(ys, xs, rtol=3e-15)
        self.assertAlmostEqual(
            ys[1, 1] - ys[0, 1], (a[4234] - 1) ** 2 - (a[3970] - 1) ** 2
        )
