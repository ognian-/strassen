import json
from math import factorial
from pathlib import Path
from unittest import TestCase


class WalkTests(TestCase):
    def test_orders(self):
        D = json.loads(
            (Path(__file__).parent / "artifacts/campaign59/spiralwalk.json").read_text()
        )
        self.assertGreater(D["floor"][1], 90228420)
        for group in D["groups"]:
            self.assertEqual(sum(r[0] for r in group["paths"]), factorial(17))
            for _v, p, *_, rules, q in group["paths"]:
                self.assertEqual(sorted(q), list(range(19, 67)))
                self.assertTrue(all(p[x - 50] < p[y - 50] for x, y in rules))

    def test_opening(self):
        from composition.fiftynine.spiralwalk import program

        D = json.loads(
            (Path(__file__).parent / "artifacts/campaign59/spiralwalk.json").read_text()
        )
        self.assertEqual(D["prices"][1:3], [D["prices"][1]] * 2)
        self.assertEqual(D["prices"][1][:4], [-19, [0, 0], 48, -67])
        self.assertEqual([len(g["paths"]) for g in D["groups"]], [18, 234, 388, 718])
        for g in D["groups"]:
            vertex, viable, M = program(g["key"])
            self.assertEqual(len({tuple(w[4:8]) for w in g["paths"]}), 1)
            for j in (24, 31, 37, 41):
                self.assertIn(j, vertex(M)[2])
                M ^= 1 << j
            self.assertTrue(viable(M, 3))
