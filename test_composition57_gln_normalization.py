"""Independent checks for which local measurements see a change in N."""

import unittest
from collections import Counter
from itertools import product

from composition.lvii_pilot.gln import normalization as panel


class LocalTests(unittest.TestCase):
    def test_derivation(self):
        for t in (0, 1, -2, 7):
            for n in range(7):
                self.assertEqual(
                    panel.power_derivative(t, n), panel.generator_spectrum(n)
                )
            # The face x=z=0 vanishes for Q_t iff t=0.
            self.assertEqual(any(-t * y * y for y in range(4)), bool(t))
            for x, y, z, w in product(range(3), repeat=4):
                dy = x
                dw = t * y + (1 - t) * z
                self.assertEqual(2 * x * dw - 2 * t * y * dy - 2 * (1 - t) * dy * z, 0)

    def test_two_exterior_blocks_over_residue_rings(self):
        for p in (2, 3):
            for j in (1, 2, 3):
                u = p**j
                for b in (0, 1, 2, 4):
                    t = p**b
                    a = sum(
                        (t * x) % u == 0 and ((1 - t) * x + y) % u == 0
                        for x, y in product(range(u), repeat=2)
                    )
                    c = sum(
                        x % u == 0 and ((1 - t) * x - t * y) % u == 0
                        for x, y in product(range(u), repeat=2)
                    )
                    self.assertEqual(u * u * a * c, p ** (2 * j + 2 * min(j, b)))

    def test_minimal_change(self):
        a, b = panel.four().values()
        for key in ("sym", "wrong", "kernel_grades"):
            self.assertEqual(a[key], b[key])
        for key in ("alt", "primitive", "tensor2", "regular_obstruction"):
            self.assertNotEqual(a[key], b[key])
        self.assertEqual(a["primitive"], ["1/2", "0", "1/4"])
        self.assertEqual(b["primitive"], ["0", "3/4", "0"])

    def test_characteristic_change(self):
        self.assertEqual(panel.generator_spectrum(2), Counter({2: 2, 3: 1, 4: 1}))
        self.assertEqual(sum(panel.power_derivative(0, 2, 2).values()), 6)
        self.assertEqual(sum(panel.power_derivative(1, 2, 2).values()), 5)
        for k, r in enumerate(panel.links(6)):
            self.assertEqual(r["0"], 2**k)
        self.assertEqual(panel.legacy()["forget_strict_count"], 14)


if __name__ == "__main__":
    unittest.main()
