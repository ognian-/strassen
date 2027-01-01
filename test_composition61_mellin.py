"""Return the Mellin price to the cubic stocks and compare every phase subset."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.sixtyone.mellin import classify, losses, matrix, walsh


def rank(rows):
    pivots = {}
    for row in rows:
        a = list(row)
        for i in range(len(a)):
            if not a[i] % 3:
                continue
            if i not in pivots:
                pivots[i] = [x * a[i] % 3 for x in a]
                break
            a = [(x - a[i] * y) % 3 for x, y in zip(a, pivots[i], strict=True)]
    return len(pivots)


class Mellin(unittest.TestCase):
    def test_orders(self):
        data = walsh()
        self.assertEqual(len(data["minors"]), 35)
        self.assertEqual(data["fourier"][0], [0, 4, 0, 0])
        for row in data["fourier"][1:]:
            self.assertTrue(all(row))

    def test_integral(self):
        r, g = classify()
        self.assertEqual({tuple(t) for a, b, t in r}, {(), (3,), (5,), (2, 2)})
        table = losses(g)["losses"]
        self.assertEqual(table[6], [6, 11, 16])
        self.assertEqual(table[18], [18, 31, None])

    def test_return(self):
        p = Path(__file__).parent / "artifacts" / "campaign61" / "orbit_repairs.json"
        records = json.loads(p.read_bytes())
        m = matrix(range(11)).tolist()
        pairs = [
            [list(map(int, r)) for r in m[1 + 2 * j : 3 + 2 * j]] for j in range(11)
        ]
        edges = [
            list(zip(*records[tag]["rows"], strict=True)) for tag in ("left", "right")
        ]
        count = [0, 0]
        for k in range(12):
            for subset in combinations(range(11), k):
                u = rank([[1] * 11] + [z for i in subset for z in pairs[i]])
                a, b = (rank([e[(-7 * i) % 11] for i in subset]) for e in edges)
                self.assertEqual(u, 1 + a + b)
                if k == 5:
                    count[0] += int(u < 11)
                    count[1] += int(max(a, b) < 5)
        self.assertEqual(count, [132, 0])


if __name__ == "__main__":
    unittest.main()
