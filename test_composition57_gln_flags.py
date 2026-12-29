"""Independent checks for the exact feedback price in the GLn assessment."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path

from composition.lvii_pilot.gln import flags as f

ARCHIVE = Path(__file__).parent / "artifacts/campaign57_pilot/gln_flags.json"


def planes(point):
    return [u for u in range(1, 8) if (u & point).bit_count() % 2 == 0]


class FlagTests(unittest.TestCase):
    def test_graph(self):
        data = json.loads(ARCHIVE.read_text())
        self.assertEqual([a for a, *_ in data["obstructions"]], list(range(4)))
        for r, side, _, clique in data["obstructions"]:
            self.assertEqual(len(set(map(tuple, clique))), 10)

            def value(i, j, d=r):
                c = sum((i >> a) % 2 * ((j >> a) % 2) for a in range(d))
                if d != 3:
                    c += ((i ^ j) >> d) % 2
                return c % 2

            for (a, b), (x, y) in combinations(clique, 2):
                U = set(planes(a)) & set(planes(x))
                V = set(planes(b)) & set(planes(y))
                self.assertIn(side, {value(i, j) for i in U for j in V})

    def test_affine(self):
        candidates = []
        for i in range(128):
            s = [u for u in range(1, 8) if i >> (u - 1) & 1]
            if len(s) < 4:
                continue
            if any(
                all(((p in f.LINES[u]) + (q in f.LINES[u])) == 1 for u in s)
                for p, q in combinations(range(1, 8), 2)
            ):
                candidates.append(s)
        self.assertEqual(
            sorted(candidates),
            sorted([u for u in range(1, 8) if u not in planes(x)] for x in range(1, 8)),
        )

    def test_mixed(self):
        # Build each response table before learning the two lines.
        tables = []
        for t in range(3):
            tab = {}
            for x, y in product(range(1, 8), repeat=2):
                if (t == 0 and 1 in (x, y)) or (t == 1 and x == y == 1):
                    continue
                tab[x, y] = f.encode(x, y, t)
            tables.append(tab)
        for i, j in product(range(1, 8), repeat=2):
            t = int(i % 2 == 0) + int(j % 2 == 0)
            decoder = {tables[t][u]: u for u in product(planes(i), planes(j))}
            self.assertEqual(sorted(decoder), list(range(9)))

    def test_spread(self):
        self.assertEqual(f.spread(2), [2, 15, 7, 11, 2])
        self.assertEqual(f.spread(3), [3, 40, 13, 25, 5])
        self.assertEqual(f.cycle(), [3, 5, 5])
        self.assertEqual(f.feedback(2, 7)[-1], [64, 32, 16, 8, 4, 3])


if __name__ == "__main__":
    unittest.main()
