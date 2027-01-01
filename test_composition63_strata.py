"""LXIII. Independent controls on marked geometry and the two arithmetic readings."""

import json
import unittest
from itertools import combinations, product
from math import gcd
from pathlib import Path

from composition.sixtythree import strata


class SignedGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = strata.run()

    def test_receipt(self):
        path = Path(__file__).parent / "artifacts/campaign63/strata.json"
        self.assertEqual(
            json.loads(json.dumps(self.record)), json.loads(path.read_text())
        )

    def test_transfer(self):
        result = self.record["transfer"]
        # P_n(1,b) is the inverse series coefficient for 1+t+b t^2.
        # Over F2 this is the product of sparse Frobenius powers.
        for d, terms in result["ruling_tests"]:
            hits = set()
            sets = [[0, 1, 2]] * (d + 1).bit_length()
            for powers in product(*sets):
                if sum(p << i for i, p in enumerate(powers)) != d + 1:
                    continue
                k = sum(1 << i for i, p in enumerate(powers) if p == 2)
                hits.symmetric_difference_update([k])
            self.assertEqual(terms, sorted(hits))
            self.assertIn(0, terms)
        self.assertEqual(result["product_multidegrees"], 363)

    def test_halves_and_deadline(self):
        # Directly solve for tangent lines through the negative double.
        candidates = []
        for x, y in product(range(13), repeat=2):
            if (y * y - x**3 + 25 * x) % 13 or not y:
                continue
            if (2 * y * (-6 - y) - (3 * x * x - 25) * (9 - x)) % 13:
                continue
            if ((3 * x * x - 25) ** 2 - (2 * x + 9) * 4 * y * y) % 13 == 0:
                candidates.append((x, y))
        self.assertCountEqual(candidates, self.record["halves"])
        self.assertEqual(self.record["halves"][:2], [(2, 7), (4, 4)])
        self.assertEqual(
            [r[2:] for r in self.record["deadlines"]],
            [(4, 4), (2, 2), (2, 2), (2, 2), (8, 4), (2, 2), (16, 4), (4, 2)],
        )

    def test_units(self):
        w = self.record["regulators"]
        self.assertEqual(w["k3_gram"], [6, 42])
        self.assertEqual(w["scroll_gram"], [4743684] * 2)
        # Rebuild a^14 from the binomial theorem in Z[s]/(s^2-7).
        from math import comb

        for parity in [0, 1]:
            total = sum(
                comb(14, j) * 11 ** (14 - j) * 4**j * 7 ** (j // 2)
                for j in range(parity, 15, 2)
            )
            self.assertEqual((total - 3**14 * w["fourteenth_power"][parity]) % 169, 0)
        self.assertIn((5, 7, 2, 4), w["digits"])
        self.assertEqual([t[-1] for t in w["digits"] if t[0] == 13], [12, 4, 3])

    def test_calendar(self):
        # All seven nonzero mod-two phases in the plus family, with
        # exact minors on surviving purchases. Even rows cannot improve
        # an obstruction at two.
        g = [(1, 1), (0, 1), (1, 0), (-2, 1), (1, -2), (0, 1), (1, 0)]
        result = self.record["prices"]
        for e, want in enumerate(result["plus"][0]["prices"]):

            def worst(installed, e=e):
                guards = []
                for survivors in combinations(installed, len(installed) - e):
                    guards.append(
                        gcd(
                            *(
                                abs(a * d - b * c)
                                for (a, b), (c, d) in combinations(survivors, 2)
                            )
                        )
                    )
                return guards

            for n in range(e + 2, want):
                self.assertTrue(
                    all(
                        any(k % 2 == 0 for k in worst(selection))
                        for selection in combinations(g, n)
                    )
                )
            self.assertTrue(
                any(set(worst(selection)) == {1} for selection in combinations(g, want))
            )
        self.assertEqual(result["plus"][0]["prices"], [2, 3, 5, 7])
        self.assertEqual(tuple(len(s["prices"]) for s in result["both"]), (16, 32))

    def test_marked_places(self):
        for (N, M), table in zip(
            [(32, 1), (21154, 85)], self.record["arc"], strict=True
        ):
            for p, i, _, row in table:
                self.assertEqual(
                    [int(x % p == 0) for x in (2 * M, 3 * N + M * i, 3 * N - M * i)],
                    row,
                )
                self.assertNotEqual((M if row[0] else 9 * N * N + M * M) % (p * p), 0)
            self.assertEqual([r[-1] for r in table[:2]], [[0, 1, 0], [0, 0, 1]])
        self.assertEqual(self.record["chart"], [(13, 84), (17, 172)])

    def test_special_graph(self):
        # At a=-1 the two automorphisms exchange 0 and infinity, and
        # composition squares to the identity on the x-line and inversion
        # on the product curve. Test their action on all visible points.
        for p, i in ((5, 2), (13, 8), (17, 4)):

            def image(P, sign, p=p, i=i):
                if P is None:
                    return (0, 0)
                x, y = P
                if x == 0:
                    return None
                return pow(x, -1, p), sign * i * y * pow(x, -2, p) % p

            pts = [None] + [
                (x, y)
                for x, y in product(range(p), repeat=2)
                if (y * y - x**3 + x) % p == 0
            ]
            self.assertEqual(sum(image(P, 1) == image(P, -1) for P in pts), 4)
            for sign in (-1, 1):
                self.assertEqual(sum(image(P, sign) == P for P in pts), 2)
                self.assertEqual(set(pts), {image(P, sign) for P in pts})
                for x, y in pts[1:]:
                    self.assertEqual(image(image((x, y), sign), sign), (x, -y % p))


if __name__ == "__main__":
    unittest.main()
