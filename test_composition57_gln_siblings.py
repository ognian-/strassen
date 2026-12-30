import unittest

from composition.lvii_pilot.gln import siblings as s


class Siblings(unittest.TestCase):
    def test_singular_only_at_some_powers(self):
        f = s.extra_frequency()
        self.assertFalse(s.primitive(f["determinant"]))
        self.assertTrue(s.primitive(f["squared"]))

    def test_actual_multiset_equalities(self):
        report = s.run()
        for key in ["mixed_full_spark", "mixed_partial", "equal_slots", "dense_rows"]:
            q = report[key]

            def read(z, q=q):
                out = [0] * q["period"]
                for i, count in z:
                    self.assertGreater(count, 0)
                    out[i] = count
                return tuple(out)

            A, B = [
                [[read(z) for z in slots] for slots in pair] for pair in q["inputs"]
            ]
            self.assertEqual(s.readings(q["rows"], A), s.readings(q["rows"], B))
            self.assertNotEqual(
                s.diagonal(A, q["targets"]), s.diagonal(B, q["targets"])
            )
            self.assertEqual(
                q["observed_mass_per_row"], q["d"] ** 2 * q["ranks"][0] * q["ranks"][1]
            )

    def test_extra_primes(self):
        self.assertEqual(len(s.nz(s.short_mask(42, 3))), 4)
        self.assertEqual(s.add(s.unit(9), s.unit(9)), s.scale(s.unit(9), 2))
