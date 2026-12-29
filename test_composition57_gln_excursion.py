"""Independent arithmetic and metamorphic tests for the type D4 example."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path

from composition.lvii_pilot.gln import excursion as e

RECEIPT = Path(__file__).parent / "artifacts/campaign57_pilot/gln_excursion.json"


def adjoin(t):
    """F_17[s]/(s²-t) by ordinary residue arithmetic."""

    def mul(a, b):
        x, y = a
        u, v = b
        return (x * u + t * y * v) % 17, (x * v + u * y) % 17

    return mul


def parity_by_roots(t, a):
    # The fraction (s-a)/(s+a) is a square over the quadratic field.
    # Its square roots have common norm equal to the sign of the class.
    mul = adjoin(t)
    vals = {
        mul((x, y), (x, -y))[0]
        for x, y in product(range(17), repeat=2)
        if mul(mul((x, y), (x, y)), (a, 1)) == (-a % 17, 1)
    }
    assert len(vals) == 1
    return (1, 16).index(vals.pop())


class ExcursionTest(unittest.TestCase):
    def test_inert_as_norm(self):
        data = json.loads(RECEIPT.read_text())["F17"]["inert_parities"]
        for t, g in data.items():
            self.assertEqual([parity_by_roots(int(t), a) for a in (1, 3)] + [1], g)
        self.assertEqual(len(data), 8)

    def test_mixed_and_marked(self):
        g, h, k = (0, 0, 1), (1, 0, 1), (0, 1, 1)
        self.assertTrue(all(e.witness(*pair) for pair in combinations([g, h, k], 2)))
        self.assertIsNone(e.witness(g, h, k))
        self.assertNotEqual(e.triple(g, h, k), 0)
        x, y = e.rho(e.times(h, g)), e.rho(e.times(k, g))
        self.assertEqual(e.joint(x, y) % 3, 0)
        self.assertNotEqual(e.uniform(x, y) % 3, 0)
        for a, b in product(e.both(x), e.both(y)):
            self.assertEqual(e.uniform(a, b), e.uniform(x, y))
            self.assertEqual(e.uniform(e.twist(a), e.twist(b)), -e.uniform(x, y))

    def test_actions(self):
        legs = [(3, 2, 1), (0, 0, 1), (2, 3, 1)]
        original = e.triple(*legs)
        self.assertNotEqual(original, 0)
        for g in e.G:
            self.assertEqual(e.triple(*(e.times(g, i) for i in legs)), original)
            self.assertEqual(e.triple(*(e.times(i, g) for i in legs)), original)
        self.assertEqual(
            {e.triple(*gs) for gs in product(*(e.choices(i) for i in legs))},
            {original, -original},
        )

    def test_ramified_control(self):
        good, bad = (json.loads(RECEIPT.read_text())[s] for s in ("F17", "F13_control"))
        for q, panel in [(17, good), (13, bad)]:
            # Smallest k for which the residue is a fourth power over F_{q^k}.
            for r in panel["ramified_quartics"]:
                k = next(
                    i for i in range(1, 5) if pow(r["residue"], (q**i - 1) // 4, q) == 1
                )
                self.assertEqual(4 * k, r["decomposition"])
                self.assertEqual(k < 4, bool(r["conjugator"]))
        self.assertEqual(bad["ramified_quartics"][0]["order"], 4)

    def test_order_and_kernel(self):
        data = json.loads(RECEIPT.read_text())
        self.assertEqual(data["center"]["centralizer"], 16)
        self.assertEqual(data["weight_search"]["remaining_dimensions"][-1], 1)
        self.assertEqual(data["group"]["triples_with_distinct_values"], 32 * 6 * 4**2)
        self.assertEqual(data["marked_inert_6_3_7"], {"1536": 32, "-1536": 32})


if __name__ == "__main__":
    unittest.main()
