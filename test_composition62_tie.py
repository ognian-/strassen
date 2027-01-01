import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.sixtytwo.tie import amplitudes


class Signs(unittest.TestCase):
    def test_isometry(self):
        old = json.loads(
            (Path(__file__).parent / "artifacts/campaign62/tie.json").read_text()
        )
        for i, j in combinations(range(256), 2):
            for x, y in zip(old["first_eight"][i], old["first_eight"][j]):
                self.assertEqual((x - y) & (y - x), (i - j) & (j - i))
        for sign, k, z in old["signed_roots"]:
            p, q = amplitudes(z, k + 15)
            self.assertEqual((p + (-1) ** sign * q) % (1 << (k + 11)), 0)
            self.assertEqual((p - (-1) ** sign * q) % 4096, 2048)
        self.assertEqual(old["two_inputs"]["early_charges"][4], [[4, 6], [4, 6]])
        self.assertEqual([x[1] for x in old["dates"]], [12, 16, 21, 22, 23, 27])
