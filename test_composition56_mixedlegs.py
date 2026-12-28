import json
import unittest
from itertools import pairwise
from pathlib import Path

from composition.fiftysix import mixedlegs as m


class Mixed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/mixedlegs.json").read_text())

    def test_receipt_sequences(self):
        for mode, d, e, _, cases in self.data["joint_and_competition"]:
            R, _ = m.graph(mode)
            A = m.OFFERS[mode]
            comp, joint = m.LEGS[mode]
            for i, j, base, costs, ties, routes in cases:
                expected = []
                for k in range(8):
                    solo = d if k & 1 else (d - e if k & 2 else 0)
                    pay = sum(f * d for h, f in enumerate((2, 1, 1)) if k >> h & 1)
                    expected.append(base + pay - i * solo - j * (d - e) * (k == 7))
                self.assertEqual(costs, expected)
                self.assertEqual(
                    ties, [k for k, t in enumerate(costs) if t == min(costs)]
                )
                for path in routes:
                    self.assertIn(path[0], R.seed)
                    self.assertGreaterEqual(path[-1], m.N)
                    self.assertLess(max(path[:-1]), m.N)
                    self.assertEqual(tuple(path[: len(R.prefix) + 1]), (*R.prefix, 3))
                    seq = iter(path[len(R.prefix) + 1 :])
                    self.assertTrue(
                        all(
                            k in seq
                            for k in [
                                5,
                                *([*comp, 5] * i if comp else []),
                                *([*joint, 5] * j),
                            ]
                        )
                    )
                    t = list(pairwise(path))
                    self.assertTrue(
                        all(a in A or a == (11, 3) or R.edges[a] for a in t)
                    )
                    self.assertEqual(
                        d * (len(t) + 4)
                        + e * t.count(A[1])
                        + sum(c * d for a, c in zip(A, m.FEES, strict=True) if a in t),
                        min(costs),
                    )

    def test_joint_order(self):
        R, _ = m.graph(1)
        D = R.D
        added = 0
        for a, b, n in self.data["coupled"]:
            self.assertEqual(D[a, b], 4)
            x = [u for u in range(m.N) if D[a, u] == 2 and D[u, b] > 2]
            y = [v for v in range(m.N) if D[a, v] > 2 and D[v, b] == 2]
            self.assertEqual(n, sum(D[u, v] == 2 for u in x for v in y))
            added += n
        self.assertEqual(added, 2584)
