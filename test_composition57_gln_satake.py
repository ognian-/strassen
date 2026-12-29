"""Independent finite-window tests on the historical compressed Hecke panel."""

import json
import math
import unittest
from collections import defaultdict
from pathlib import Path

from composition.lvii_pilot.gln import satake as s


class SatakeTest(unittest.TestCase):
    def test_compressed_words(self):
        old = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign57_pilot/gln_satake.json"
            ).read_text()
        )["historical"]
        matrices = {"+": old["T_plus"], "-": old["T_minus"]}
        obs = {"": (1, 0, 0, 0, 0, 0)}
        for length in range(1, 11):
            obs = {
                w + sign: tuple(
                    sum(x * m[i][j] for i, x in enumerate(v)) for j in range(6)
                )
                for w, v in obs.items()
                for sign, m in matrices.items()
            }
            groups = defaultdict(set)
            for w, v in obs.items():
                groups[w.count("+")].add(v[0])
            div = math.gcd(*(a - min(g) for g in groups.values() for a in g))
            self.assertEqual(div % 56, 0)
            if length < 6:
                self.assertEqual(div, 0)
            if length == 6:
                self.assertEqual(
                    (obs["+++---"][0], obs["+-+-+-"][0], div), (1491, 1435, 56)
                )

    def test_shell_rank(self):
        for d in range(3, 8):
            for r in range(1, 5):
                rank = sum(s.defect(a, 3, r) != 0 for a in s.states(d, r))
                if r == 1:
                    n = d - 1 - int(d % 2 == 0)
                else:
                    n = sum(
                        math.comb(r + d - i - j - 2, d - i - j)
                        for i in range(1, d)
                        for j in range(1, d - i + 1)
                        if i != j
                    )
                self.assertEqual(rank, n)

    def test_equal_nonzero_losses(self):
        balanced = (0, 1, 2)
        for t in (1, -1):
            self.assertEqual(
                s.from_state(balanced, 2, t, 3)[balanced]
                - s.from_state(balanced, 2, t, 2)[balanced],
                4,
            )
        self.assertEqual(s.defect(balanced, 2, 2), 0)

    def test_independent_neighbors(self):
        for t in (1, -1):
            for a in [(0, 0, 2, 3), (0, 1, 1, 1), (0, 2, 2, 2)]:
                self.assertEqual(s.direct(a, 3, t), dict(s.step(a, 3, t)))
        self.assertEqual(s.replay()["orbit_sizes"], [1, 7, 7, 28, 42, 28])
        self.assertEqual(s.replay()["commutator_support"], [[3, 3, 2], [5, 5, -2]])


if __name__ == "__main__":
    unittest.main()
