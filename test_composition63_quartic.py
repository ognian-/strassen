"""Independent checks for the two-vertex and hyperplane certificates."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path

from composition.sixtythree import quartic
from composition.sixtytwo.quartic import cone_rank


class Quartic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(
            (Path(__file__).parent / "artifacts/campaign63/quartic.json").read_text()
        )

    def test_intersection(self):
        glue = self.record["glue"]
        self.assertEqual(json.loads(json.dumps(quartic.joint())), glue)
        self.assertEqual(glue["joint_saturation_factors"], [[2, 2], [1, 2], [1, 1]])
        # Count the link characters directly in the Fermat box.
        rank = sum(sum(v) % 4 == 0 for v in product((1, 2, 3), repeat=6))
        self.assertEqual(rank, glue["boundary"])
        self.assertEqual(glue["joint"], 2 * 3**6 - rank)
        self.assertEqual(glue["fixed"] + glue["negative"], glue["joint"])
        self.assertEqual(glue["total"] - 2 * 3**6, glue["middle"])

    def test_field_coverage(self):
        self.assertEqual(quartic.fields(), self.record["fields"])
        words = [w for w in product((-1, 0, 1), repeat=8) if not sum(w)]
        trig = [w for w in words if set(w) == {-1, 0, 1}]
        zero_patterns = {tuple(i for i, v in enumerate(w) if not v) for w in trig}
        self.assertEqual(
            self.record["fields"]["ranks"],
            [len(trig) - len(zero_patterns), len(trig), len(words)],
        )
        self.assertEqual(
            self.record["fields"]["closures"],
            [[3, 8, 15], [4, 12, 16], [4, 12, 14, 16]],
        )
        # Work directly on all 127 nonempty even zero sets.
        sets = {v for v in range(1, 256) if not v.bit_count() % 2}
        known = {v for v in sets if not v & 3}
        while True:
            new = known | {
                v ^ e
                for v in known
                for e in (3, 6, 12, 24, 17)
                if v & e in (0, e) and v ^ e
            }
            if new == known:
                break
            known = new
        self.assertEqual(known, sets)

    def test_ten(self):
        counts = [
            [626, 7, 6, 4, 4, 4, 0],
            [1981, 98, 65, 53, 43, 7, 0],
            [6061, 634, 111, 109, 46, 27, 0],
            [17971, 210, 210, 15, 0, 0, 0],
        ]
        for number, stages in enumerate(counts, 7):
            line = self.record["lists"][str(number)]
            self.assertEqual(line["stages"], stages)
            self.assertEqual(stages[-2], len(line["cases"]))
            for label, a, b, reps, skips, loss, alive in line["cases"]:
                g = list(zip(label[::2], label[1::2], strict=True))
                self.assertEqual(len(g), number)
                self.assertTrue(all(i < j for i, j in g))
                self.assertFalse(alive)
                self.assertGreaterEqual(skips, 0)
                self.assertGreater(reps, 0)
                self.assertLessEqual(max(a, b), (10 - number) * 51)
                self.assertGreater(loss, 0)
        self.assertEqual(self.record["lists"]["10"]["split_min"], 8)

    def test_extreme_charge(self):
        # The first ten-cone survivor after matching has only six sites.
        g = [
            (0, 1),
            (0, 1),
            (0, 2),
            (0, 3),
            (0, 4),
            (0, 5),
            (1, 2),
            (1, 3),
            (1, 4),
            (2, 3),
        ]
        disjoint = sum(not (set(e) & set(f)) for e, f in combinations(g, 2))
        self.assertEqual(disjoint, 14)
        sizes = [
            sum(sum(w) == 2 for w in product((-1, 0, 1), repeat=m)) for m in (6, 4, 2)
        ]
        self.assertEqual(sizes, [90, 10, 1])
        self.assertEqual(2 * (sizes[0] - 10 * sizes[1] + disjoint * sizes[2]), 8)

    def test_star_control(self):
        # One phase on each of the seven spokes, no cycle gains.
        s = [(0, i, 0) for i in range(1, 8)]
        r = self.record["lists"]["7"]["cases"][-1]
        self.assertEqual(r[0], "01020304050607")
        self.assertEqual(r[-2], 244)
        self.assertEqual(cone_rank(s) + r[-2], 1107)


if __name__ == "__main__":
    unittest.main()
