import unittest
from collections import Counter
from itertools import product
from math import acos, floor, pi, sqrt

from composition.fiftyfive._motionmenus import demands
from composition.fiftyseven import jointorders, scaledlag, threefold
from composition.fortyseven.common import past
from composition.liv_pilot.punctures import cells


class Threefold(unittest.TestCase):
    def test_all_deletions(self):
        R, inner, W = jointorders.data()
        control = past(57, "allfaces")[0]
        for free, key in enumerate(["based", "free"]):
            singles = Counter()
            sizes = Counter()
            for e, first, L, bad, degree in demands(R, W, False, free):
                if len(L) == 1:
                    continue
                sizes.update(b.bit_count() for b in bad)
                singles[sum(b.bit_count() == 1 for b in bad)] += 1
                self.assertTrue(all(b & inner for b in bad))
            target = control[key]
            self.assertEqual(sizes, {int(k): v for k, v in target["cells"].items()})
            self.assertEqual(singles, {int(k): v for k, v in target["single"].items()})

    def test_panels(self):
        D = past(57, "threefold")
        panels = threefold.bank(6, threefold.base())
        self.assertEqual(panels, D["panels"])
        inner = {i for i, (*_, r, o) in enumerate(cells(6), 1) if r < 6}
        self.assertEqual(set.union(*map(set, panels)), inner)
        self.assertTrue(all(len(r) == len(set(r)) == 74 for r in panels))
        self.assertEqual(D["both"], D["based"])
        self.assertEqual(D["summary"][2:4], [0, 3742])
        for name in ("based", "free", "both"):
            self.assertEqual(sum(D[name]["walks"]), 17153136)
            self.assertEqual(sum(D[name]["tables"]), 4498216)
            self.assertEqual(D[name]["walks"][-1], 0)

    def test_three_large_faces(self):
        for sides in product((2, 3), repeat=3):
            result = scaledlag.disclose(sides)
            self.assertEqual(
                set(result["cyclic"]),
                {(4 * sum(sides) - 18, 3), (4 * sum(sides) - 12, 6)},
            )
            self.assertTrue(all(s > 1 for s in result["faces"]))
            self.assertEqual(result["receipts"][-1], [3, 6, 2])

    def test_angles(self):
        for n, r, R, raw, best in past(57, "scaledlag")["clock"]:
            b = (8 * n - 30) ** 2
            for c, d, (m, tie) in [(b, b + 9, raw), (r, R, best)]:
                if tie:
                    self.assertEqual((n, m, d), (6, 4, 4 * c))
                else:
                    self.assertEqual(1 + floor(pi / acos(sqrt(c / d))), m)
        self.assertEqual(scaledlag.phase(1, 2), (5, True))
        self.assertEqual(scaledlag.phase(3, 4), (7, True))


if __name__ == "__main__":
    unittest.main()
