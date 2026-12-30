import unittest

from composition.lvii_pilot.gln import probe_checks as z


class CofactorGeometry(unittest.TestCase):
    def test_six(self):
        self.assertEqual(len(z.identifications()), 6)
        self.assertEqual(
            [
                r["equal_by_translation"]
                for r in z.triangles()
                if r["equal_by_translation"]
            ],
            [[z.ZERO]],
        )

    def test_distinct_holes(self):
        self.assertEqual(z.grids()[0]["missing_xz"][0], [(0, 0), (1, 1)])
        self.assertFalse(z.lines()[1]["triple_differences"])

    def test_cube(self):
        self.assertEqual(z.boxes()["tetrahedron_normalized_volumes"][0], 6)
        self.assertEqual(z.marginals()["perturbed_moment"], z.Z)

    def test_wrong_sign(self):
        p = z.V[0].copy()
        p[next(iter(p))] *= -1
        with self.assertRaises(AssertionError):
            z.matching_kernels(p)
