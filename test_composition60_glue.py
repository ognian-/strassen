"""Independent cuts, marginals and loss checks for the two historical charts."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.sixty.glue import comparison, population, uniform

ROOT = Path(__file__).resolve().parent


class GlueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "artifacts/campaign60/glue.json").read_text())

    def test_comparison(self):
        self.assertEqual(self.data["comparison"], comparison())
        self.assertEqual(len(comparison()["tetrahedron"]), 8)

    def test_uniform(self):
        self.assertEqual(
            [uniform(m, h) for m in range(2, 7) for h in range(1, m + 1)],
            self.data["uniform"],
        )

    def test_archived_certificates(self):
        for r, record in enumerate(self.data["charts"], 1):
            adj, edges, faces, triangles, squares, color = population(r)
            slots = {e: i for i, e in enumerate(edges)}
            # Use edge cycles in the quotient by surviving triangles directly.
            for holes, bank in record["examples"].values():
                labels = set(holes)
                missing = [
                    t
                    for t, q in zip(triangles, faces, strict=True)
                    if labels.isdisjoint(q)
                ]
                rows = []
                for path in bank:
                    self.assertTrue(labels.isdisjoint(path))
                    rows.append(
                        sum(
                            1 << slots[tuple(sorted(e))]
                            for e in zip(path, path[1:] + path[:1])
                        )
                    )
                n = sum(labels.isdisjoint(e) for e in edges) - len(adj) + len(holes) + 1
                for lost in range(len(rows)):
                    space = {}
                    for row in missing + rows[:lost] + rows[lost + 1 :]:
                        while row and (row & -row) in space:
                            row ^= space[row & -row]
                        if row:
                            space[row & -row] = row
                    self.assertEqual(len(space), n)
            # Opposite corners of the two-color rectangle.
            mask = [
                sum(
                    1 << i
                    for i, (u, v) in enumerate(edges)
                    if (color[u] in q) != (color[v] in q)
                )
                for q in ({0}, {1}, {0, 1})
            ]
            self.assertEqual(mask[0] ^ mask[1], mask[2])
            for seq, answer in ((triangles, 1), (squares, 0)):
                self.assertEqual(
                    {sum((z & x).bit_count() // 2 for x in mask) % 2 for z in seq},
                    {answer},
                )
            self.assertEqual(
                sum(q[6] for q in record["pairs"]), len(list(combinations(adj, 2)))
            )
