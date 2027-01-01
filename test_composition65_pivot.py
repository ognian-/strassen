from itertools import product
from unittest import TestCase

from composition.fortyseven.common import past
from composition.sixtyfive.pivottime import policy


class Pivots(TestCase):
    def test_exact_joint(self):
        D = past(65, "pivotpack")
        R = past(65, "pivotmenus")
        self.assertEqual(len(D["kernel"]), 192)
        self.assertEqual(R["ranks"], [8, 6, 16, 13, 13])
        for i, j, x, y in R["menu"]:
            self.assertIn(x, dict(D["F"][i]))
            self.assertIn(y, dict(D["answers"]["3"][j]))
            for a, b in product(range(3), repeat=2):
                if a == i or b == j:
                    continue
                f, g = D["F"][a], D["answers"]["3"][b]
                self.assertNotIn(x, dict(f))
                self.assertNotIn(y, dict(g))
                self.assertEqual(
                    sum(
                        r * s * (-1) ** ((u & v).bit_count())
                        for u, r in f
                        for v, s in g
                    ),
                    -1,
                )
        self.assertEqual({q[2] for q in R["small"][1]}, {1960, 5880})
        self.assertEqual({q[2] for q in R["small"][0]}, {12, 24})
        for row in R["small"]:
            for _, _, _, choices in row:
                self.assertEqual(len({(x, y) for _, _, x, y in choices}), 9)

    def test_drifting_bad_report(self):
        for r in (1, 3, 7, 23):
            good = [0] * (r - 1) + [8]
            for b in range(3):
                err = [i + 1 for i in range(r)]
                self.assertEqual(policy(r, good, b, err)[:2], (r - 1, 8))
            bad = [0] * (r - 1) + [1]
            self.assertEqual(policy(r, good, 0, bad)[2], 2 * r + 1)
        Q = past(65, "pivottime")
        self.assertEqual([x[-1] for x in Q["coefficient"]], [3, 5, 7, 9, 11])
        self.assertTrue(all(sum(row) >= 3 for row in Q["geometry"]))
