"""LXVI. Independent controls for the quartic and arithmetic strata."""

import json
import unittest
from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path

from composition.sixtyfive.quartic import NEAR, PANEL
from composition.sixtysix.quartic_suffix import CASES


def ledger(suffix=""):
    p = Path(__file__).parent / "artifacts/campaign66" / f"quartic{suffix}.json"
    return json.loads(p.read_text())


class TestQuartic(unittest.TestCase):
    def test_nodes(self):
        data = ledger()
        self.assertEqual(data["walsh"], [127] + [-1] * 127)
        weights = []
        for n in range(4):
            support = 0
            for j in combinations(range(6), n):
                for v in product((-1, 1), repeat=7 - n):
                    signs = dict(
                        zip([i for i in range(7) if i not in j], v, strict=True)
                    )
                    if n == 0:
                        support += 1
                    if n == 1:
                        support += (
                            j[0] < 3
                            and len({signs[i] for i in range(3) if i in signs}) == 2
                        )
                    if n == 2 and j[0] < 3 <= j[1]:
                        support += all(
                            len({signs[i] for i in block if i in signs}) == 2
                            for block in (range(3), range(3, 6))
                        )
                    if n == 3:
                        support += {x // 2 for x in j} == {0, 1, 2}
            weights.append(support)
        self.assertEqual(weights, [128, 96, 72, 128])
        self.assertEqual([x[-1] for x in data["distances"]], weights)
        self.assertEqual(2 * (2 * 16 * (12 - 24 + 16) - 128 - 16**2 // 4), -128)

    def test_deletion(self):
        cases = ledger("_gaps")
        self.assertTrue(all(groups == [255] for _, groups, _ in cases["near"]))
        self.assertTrue(all(not r[-1] for r in ledger()["near"]))
        self.assertEqual(len(NEAR), 10)
        self.assertEqual(len(PANEL), 11)
        self.assertEqual(cases["supplements"][1][-1], CASES)
        self.assertEqual([x[2] for x in ledger("_suffix")["candidates"]], [0] * 4)
        # Reconstruct the complement bits by complex products before division.
        for t in (27, 95, 255):
            for c, h in NEAR:
                s = t.bit_count() // 2
                if (c & t).bit_count() != s:
                    continue
                for a in range(256):
                    if a & ~t or a.bit_count() != s:
                        continue
                    r = 1
                    for j in range(8):
                        if t >> j & 1:
                            b = (-1) ** (h >> j & 1) * 1j ** (c >> j & 1)
                            r *= b if a >> j & 1 else b.conjugate()
                    self.assertEqual(
                        r,
                        1j ** (-s)
                        * (-1) ** ((a & c).bit_count() + (t & h).bit_count()),
                    )

    def test_mixed(self):
        m = ledger("_mixed")
        self.assertEqual(min(row[2] for row in m["double_star"]), 58)
        self.assertEqual(len(m["double_star"]), 124)
        self.assertEqual(
            [row["candidates"] for row in m["mixed"] if row["cones"] == 8],
            [[["0101020304050607", 160, 0]]],
        )
        self.assertEqual(
            [s for s, n, _ in ledger("_recheck")["survivors"] if n], ["01010203121323"]
        )
        self.assertEqual(
            [s for s, n, _ in ledger("_pair")["survivors"] if n],
            ["010203040512", "010203121323"],
        )
        # Every candidate with different cuts on the last star has an undivided pair.
        for u, v in combinations([3, 4, 5], 2):
            for bit in (0, 1):
                self.assertIn(0, [bit ^ (x == u) ^ (x == v) for x in (3, 4, 5, 6)])
        for a, b in product(range(5), repeat=2):
            x, y = a * (4 - a), b * (4 - b)
            self.assertGreater(
                1 + a * b + (4 - a) * (4 - b) + x * y + (6 - x) * (6 - y), 20
            )
        # Re-derive the degree-four permutation bound by elimination modulo 101.
        rows = {}
        for p in permutations(range(4)):
            v = [1] + [-int(p[i] == j) for i, j in product(range(4), repeat=2)]
            for i, a0 in enumerate(v):
                if not a0:
                    continue
                if i not in rows:
                    rows[i] = [x * pow(a0, -1, 101) % 101 for x in v]
                    break
                v[:] = [(x - a0 * y) % 101 for x, y in zip(v, rows[i])]
        self.assertEqual(len(rows), 10)

    def test_stocks(self):
        data = ledger("_stock")
        self.assertEqual(ledger()["real_mod47"], 531)
        for t, p, q in [("real", 910, 47), ("gaussian", 1036, 1)]:
            self.assertEqual(data[t]["parity"], p)
            for i, (_, _, v) in enumerate(data[t]["sectors"]):
                d = gcd(*v) if v else 1
                self.assertEqual(d // (d & -d), q * q if i == 2 else 1)

    def test_marks(self):
        def S(z):
            p, u, e, d = z
            # Coefficients in v,p,q,u using e = 2p+2u-v.
            a, b, c, f = -e, p + 2 * e + d, -d, u + 2 * e
            # Exchange with orientation reversal.
            a, b, c, f = -a, -c, -b, -f
            # Return to p,u,e,d, then flip the first two by (AZ)^2.
            return (-2 * a - b - c, -2 * a - f, -a, -c)

        for z in product(range(2), repeat=4):
            p, u, e, d = z
            self.assertEqual(S(z), (p, u, -e, d + p + 2 * e))
            self.assertEqual(S(S(z)), (p, u, e, d + 2 * p))

    def test_arithmetic(self):
        a = []
        for i in range(4):
            a.append(
                [
                    ([1, -1, 0, 0] if not i % 2 else [0, 0, 1, -1])[(j - i) % 4]
                    for j in range(4)
                ]
            )
        self.assertFalse(any(map(sum, a)))
        self.assertFalse(any(map(sum, zip(*a))))
        self.assertNotEqual(a[0][1], a[0][3])
        for i, j in product(range(4), repeat=2):
            self.assertEqual(a[i][j] + a[(i + 1) % 4][(j + 1) % 4], (-1) ** (i + j))

        def measurements(v):
            return [
                (180 * c + 7 * v * d) % 709
                for c, d in ((1, 0), (0, 1), (1, 1), (1, -1), (1, 2))
            ]

        x, y = map(measurements, (146, 563))
        self.assertEqual(set(x[:3]) & set(y[:3]), {180})
        self.assertEqual(
            sorted(t * t % 709 for t in x[:4]), sorted(t * t % 709 for t in y[:4])
        )
        self.assertEqual(len({t * t % 709 for t in x[2::2] + y[2::2]}), 4)
