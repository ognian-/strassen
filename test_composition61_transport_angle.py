"""Independent cut, energy and square tests for the circle-valued lifts."""

import itertools as it
import json
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

from composition.sixtyone.transport import edges, label, pairs


class Angles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign61/transport_angle.json"
            ).read_text()
        )

    def test_orders(self):
        cycles = self.data["full"]["cycles"]
        self.assertEqual(len(set(map(tuple, cycles))), 144)
        counts = Counter()
        for path in cycles:
            self.assertEqual(path[0], 0)
            self.assertLess(path[1], path[-1])
            self.assertEqual(sorted(path), list(range(16)))
            for x, y in zip(path, path[1:] + [0], strict=True):
                self.assertEqual((x ^ y).bit_count(), 1)
            for x in range(16):
                for i, j in pairs:
                    if x & ((1 << i) | (1 << j)):
                        continue
                    a, b = x ^ (1 << i), x ^ (1 << j)
                    # In cyclic order the antipode is strictly between the neighbors.
                    m, n = sorted(
                        (
                            (path.index(a) - path.index(x)) % 16,
                            (path.index(b) - path.index(x)) % 16,
                        )
                    )
                    self.assertTrue(
                        m < (path.index(x ^ a ^ b) - path.index(x)) % 16 < n
                    )
            diffs = [abs(8 - abs(path.index(a) - path.index(b))) for a, b in edges]
            self.assertEqual(set(diffs), {1, 3, 5, 7})
            counts[sum(t * t for t in diffs)] += 1
        self.assertEqual(counts, {992: 96, 1024: 48})

    def test_laws(self):
        self.assertEqual(self.data["by_modulus"], {"4": 13, "8": 22, "16": 1})
        self.assertEqual(self.data["five_by_law"], {"8": 20, "16": 10, "32": 2})
        for mask, a in self.data["masks"].items():
            q, h = a["q"], a["h"]
            clique = max(
                len(S)
                for s in range(1, 5)
                for S in it.combinations(range(4), s)
                if all(int(mask) >> pairs.index(e) & 1 for e in it.combinations(S, 2))
            )
            self.assertEqual(q, 2**clique)
            # Integrate the difference of the proposed and original transports modulo 4q.
            f = {0: 0}
            for x, y in edges:
                step = 2 * ((h[y] - h[x]) % q) - q
                self.assertLessEqual(abs(step), q - 2)
                z = (f[x] + step + 2 * q * ((int(mask) & label(x, y)).bit_count())) % (
                    4 * q
                )
                self.assertEqual(f.setdefault(y, z), z)

    def test_spectral(self):
        mat = np.zeros((16, 16), dtype=int)
        for x, y in edges:
            mat[x, y] = mat[y, x] = (-1) ** label(x, y).bit_count()
        np.testing.assert_array_equal(mat @ mat, 4 * np.eye(16))
        self.assertEqual(self.data["open"], [0, 4, -1, 0, 14, 32])

    def test_paths(self):
        for name, c in self.data["sparse"].items():
            n = len(c["paths"])
            self.assertEqual(sum(c["turns"].values()), n * (1 << (n - 1)))
            self.assertEqual(
                max(c["paths"]), 4 if name.startswith("cycle") and n % 2 else 3
            )
