"""Controls for the Campaign XI proposal. Compute carries from integer quotients."""

import json
from fractions import Fraction
from itertools import product
from pathlib import Path
from unittest import TestCase

from composition import rdic_fox_pilot as pilot
from test_composition10 import two_adic_pivots


def total(loop, divisor):
    # The endpoint quotient differences in a full turn telescope to zero.
    return sum((1 if x > y else -1) * (abs(x - y) // divisor) for x, y in zip(loop, loop[1:]))


class ObservationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        source = json.loads((pilot.ARCHIVE / "digits.json").read_text())["complexes"]
        path = Path(__file__).parent / "artifacts/campaign11/rdic_fox_pilot.json"
        cls.saved = json.loads(path.read_text())
        cls.rows = {
            r["centre"]: {
                b: [tuple(total(w, b**j) for w in r["loops"]) for j in range(1, 33)]
                for b in pilot.BASES
            }
            for r in source
        }

    def test_replay(self):
        self.assertEqual(json.loads(json.dumps(pilot.run())), self.saved)

    def test_all_projections(self):
        self.assertEqual(len(self.rows), 10)
        for r in self.saved["survey"]:
            n = r["centre"]
            exceptions = {tuple(x["bases"]): x["nonunits"] for x in r["exceptions"]}
            for mask in range(1, 64):
                bs = tuple(b for i, b in enumerate(pilot.BASES) if mask >> i & 1)
                four = int(n == 3085553 and 2 in bs and 10 in bs)
                two = int(n == 1524181 and bs == (12,))
                self.assertEqual(exceptions.get(bs, []), [2] * two + [4] * four)
                rank = r["ranks_by_mask"][mask // 16][mask % 16]
                rows = [v for b in bs for v in self.rows[n][b] if any(v)]
                self.assertEqual(two_adic_pivots(rows, 8), [rank - two - four, two, four])

    def test_obstruction_modulo_eight(self):
        # A simultaneous lift through modulus four with odd last coordinate.
        c = self.rows[3085553]
        x = dict.fromkeys((1, 2, 5, 6, 13, 15, 16, 41), -2)
        x.update({3: 1, 4: 1, 44: -1, 46: 1})
        for b in (2, 4, 8, 10):
            for row in c[b]:
                self.assertEqual(sum(row[i - 1] * v for i, v in x.items()) % 4, 0)
        # Any simultaneous lift through eight must have even last coordinate.
        dual = [
            -3 * a[16] - a[18] + 2 * a[19] + d[3] + d[4] for a, d in zip(zip(*c[2]), zip(*c[10]))
        ]
        self.assertEqual(dual, [0] * 45 + [4])

    def test_obstruction_modulo_four(self):
        rows = self.rows[1524181][12]
        self.assertTrue(all((r[0] - r[1] + r[26]) % 2 == 0 for r in rows))
        self.assertEqual([a + b for a, b in zip(rows[3], rows[4])], [-2] + [0] * 30 + [2])

    def test_primitive_guard(self):
        with self.assertRaises(ValueError):
            pilot.extend(self.rows[1524181], [12], 10)

    def test_common_lift_and_geometric_cutoff(self):
        # Tiny model: C=(1,0) and D=(1,4) both have primitive image.
        def lifts(k, rows):
            q = 2**k
            return {
                (x % 2, y % 2)
                for x, y in product(range(q), repeat=2)
                if all((x + a * y) % q == 0 for a in rows)
            }

        self.assertEqual(lifts(3, [0]) & lifts(3, [4]), {(0, 0), (0, 1)})
        self.assertEqual(lifts(3, [0, 4]), {(0, 0)})
        codims = [2 - (len(lifts(k, [0, 4])).bit_length() - 1) for k in (1, 2, 3)]
        self.assertEqual(codims, [1, 1, 2])
        for q in (Fraction(1, 2), Fraction(2, 3)):
            # The last term collects the entire tail after both directions appear.
            weights = [1 - q, q * (1 - q), q**2]
            self.assertEqual(sum(a * b for a, b in zip(codims, weights)), 1 + q**2)


class MomentTests(TestCase):
    def test_recovery(self):
        for counts in product(range(3), repeat=5):
            powers = [sum(m * j**n for j, m in enumerate(counts)) for n in range(5)]
            self.assertEqual(pilot.reconstruct(powers), list(counts))
        with self.assertRaises(ValueError):
            pilot.reconstruct([1, 1, 2])
        with self.assertRaises(ValueError):
            pilot.inverse_control([8], 2)

    def test_missing_orders(self):
        a = pilot.inverse_control([1, 2, 16, 16], 5)["normalized_coefficients"]
        b = pilot.inverse_control([1, 4, 4, 32], 5)["normalized_coefficients"]
        self.assertEqual(a[:2], b[:2])
        self.assertNotEqual(a[2], b[2])
