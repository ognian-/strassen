"""Independent tests of monodromy recovery, including actual finite-field arrows."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.lvii_pilot.gln import monodromy as m


def images(rows, v):
    return sum((((r & v).bit_count() & 1) << i) for i, r in enumerate(rows))


def composition_ranks(dims, arrows):
    result = [tuple(dims)]
    for k in range(1, len(dims)):
        row = []
        for i in range(len(dims) - k):
            values = range(1 << dims[i])
            for arrow in arrows[i : i + k]:
                values = {images(arrow, v) for v in values}
            row.append(len(values).bit_length() - 1)
        result.append(tuple(row))
    return tuple(result)


class MonodromyTests(unittest.TestCase):
    def test_all_binary_arrows(self):
        # Exhaust the matrices, without assuming the interval representation.
        f = (1, 2, 2, 1)
        choices = [list(product(range(1 << f[i]), repeat=f[i + 1])) for i in range(3)]
        observed = set()
        for arrows in product(*choices):
            rows = composition_ranks(f, arrows)
            self.assertLessEqual(m.restore(rows), 4)
            self.assertEqual(
                rows, tuple(m.ranks(m.barcode(rows), 4, k) for k in range(4))
            )
            observed.add(rows)
        self.assertEqual(len(observed), 18)

    def test_switch_and_twists(self):
        for k in (1, 2, 5, 9):
            x, y = m.switched(k, 4)
            self.assertEqual(sum(b - a + 1 for a, b in x), 2 * k)
            self.assertEqual(sum(b - a + 1 for a, b in y), 2 * k)
            for j in (k, k + 2):
                sx, sy = m.tensor_kernel(x, j), m.tensor_kernel(y, j)
                self.assertEqual(sx - sy, {k + 3: 1} if k == j else {})
                self.assertFalse(sy - sx)
            # Shifted direct sums with disjoint supports pack all lengths.
            stride = 4 * k + 8
            z = {
                j * stride + r: c
                for j in range(1, k + 1)
                for r, c in m.spectrum(x, j).items()
            }
            for j in range(1, k + 1):
                unshifted = {r % stride: c for r, c in z.items() if r // stride == j}
                self.assertEqual(unshifted, m.tensor_kernel(x, j))

    def test_low_and_high_cuts(self):
        for f, price in [
            ((2, 0, 2), 0),
            ((1, 1, 1, 1), 1),
            ((1, 2, 2, 1), 3),
            ((2, 1, 2, 0, 1, 2, 1), 2),
        ]:
            self.assertEqual(m.bound(f), price)
            for bars in m.modules(f):
                t = tuple(m.ranks(bars, len(f), k) for k in range(len(f)))
                self.assertEqual(m.extend_by_cuts(t[: price + 1]), t)

    def test_minimax(self):
        data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign57_pilot/gln_monodromy.json"
            ).read_text()
        )
        self.assertEqual(sum(r["modules"] for r in data["fixed"]), 4883)
        self.assertEqual(
            [x["minimum_queries"] for x in data["adaptive"]], [1, 2, 2, 2, 3, 3, 3]
        )
        self.assertEqual(m.thin(4), data["adaptive"][3])
        self.assertEqual(data["adaptive"][-1]["adaptive"], 8)
