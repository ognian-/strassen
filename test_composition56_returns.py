"""LVI. Detect missing-pair failure using actual projector products."""

from fractions import Fraction as Q
from itertools import permutations
from unittest import TestCase

from sympy import Matrix

from composition.fiftyfive.threeframes import addresses, crossed
from composition.fiftyfour.common import past
from composition.fiftysix.returns import links


class Return(TestCase):
    def test_partial(self):
        for report in past(56, "returns")["stations"]:
            p, q = [[Q(z) for i, j, z in report[k]["links"]] for k in ("out", "back")]
            self.assertEqual(p[0], Q(report["price"]))
            self.assertEqual(sum(p), 1)
            self.assertEqual(sum(q), 1)
            self.assertEqual(p[0] + p[1] * q[1], 0)
            for k, n in [("out", 2), ("back", 2), ("grid", 3)]:
                t = report[k]
                self.assertEqual(t["direct"], 20 * n)
                self.assertEqual(
                    {tuple(row[1]) for row in t["bills"]}, set(permutations(range(n)))
                )
                self.assertEqual({tuple(row[2]) for row in t["bills"]}, {(20,) * n})
            self.assertEqual(report["both"]["ranks"], 22)

    def test_offdiagonal(self):
        V = past(55, "threeframes")["frames"]
        for k, r in zip((3, 4), past(56, "returns")["controls"], strict=True):
            self.assertEqual(r, [V[k]["graph"], V[k]["compressions"]])
        for W, expected in [
            (V[3]["terms"], [True, False, True]),
            (V[4]["terms"], [False] * 3),
        ]:
            # Group equal projective labels (already normalized).
            ops = {}
            for s, w, n in W:
                short = tuple(map(Q, s))
                o = crossed(short, Matrix(w) * Matrix(n).T)
                ops[short] = ops.get(short, 0 * o) + o
            for i, success in enumerate(expected):
                K = addresses([i])
                K += [12 + j for j in K]
                J = sorted(set(range(24)) - set(K))
                A = Matrix.vstack(*(p.extract(J, K) for p in ops.values()))
                B = Matrix.hstack(*(p.extract(K, J) for p in ops.values()))
                self.assertEqual((A * B).is_zero_matrix, success)

    def test_new_controls(self):
        # A non-coordinate scalar from neither prefix keeps the same star.
        _, T = links(3, ((0, 1, Q(2, 7)), (0, 2, Q(5, 7))))
        self.assertEqual(T["arrows"], [[0, 1, 4, 6], [0, 2, 4, 6]])
        self.assertEqual(T["ranks"], 18)
