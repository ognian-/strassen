"""Independent arithmetic and incidence checks for the graph construction."""

import itertools
import json
import unittest
from pathlib import Path

from composition.sixtyone import weave, weave_net, weave_support


class Weave(unittest.TestCase):
    def archive(self, suffix=""):
        return json.loads(
            (
                Path(__file__).parent
                / "artifacts"
                / "campaign61"
                / ("weave" + suffix + ".json")
            ).read_text()
        )

    def test_types(self):
        for d, t in [(7, (1, 1, 3)), (9, (1, 2, 4)), (11, (1, 1, 3))]:
            a = weave.triples(*t, d)
            rows = weave.types(a, d)
            self.assertFalse(weave.opposite(rows))
            for r in rows:
                self.assertEqual(r.count("+"), 2)
            for i, j in itertools.combinations(range(4), 2):
                self.assertTrue(any(r[i] == r[j] for r in rows))
        self.assertEqual(weave.sextic()["required"], 48)

    def test_signals(self):
        rows = self.archive()["seventh"]
        self.assertEqual(len(rows["trees"]), 16)
        self.assertEqual(sum(r["type"] == "star" for r in rows["trees"]), 4)
        for x in rows["lines"]:
            a, b, c, u, v, w = x
            self.assertFalse(
                any(t % 7 for t in (a + b + u, -a + c + v, -b - c + w, u + v + w))
            )
        for t in rows["trees"]:
            for edges, n, m, k in t["prices"]:
                self.assertEqual(bool(k), len(edges) == 3)
                self.assertLessEqual(20, n * m)

    def test_lattice(self):
        a = weave.lattice(7, 2)
        self.assertEqual(a["read"]["legacy"], [2401] * 6)
        self.assertEqual(a["read"]["internal"], [16807] * 5 + [117649])
        self.assertEqual(a["excess"], [0, 1, -5, 31])
        self.assertEqual(a["denominator"], 49)

    def test_five_certificates(self):
        a = self.archive("_net")["5"]
        self.assertEqual(len(a["residual"]), 6)
        for x, us in a["residual"]:
            self.assertEqual(len(us), 4)
            self.assertTrue(
                all(
                    any(
                        sum((r - s) * v for r, s, v in zip(y, x, u, strict=True)) % 5
                        == 1
                        for u in us
                    )
                    for y in weave_net.points(5)
                    if list(y) != x
                )
            )

    def test_last_line(self):
        P = weave_net.points(7)
        self.assertEqual(len(P), 85)
        for x in P:
            self.assertTrue(
                any(
                    sum(
                        1
                        for i in range(1, 7)
                        if all(
                            weave_net.array(
                                7, tuple(a + i * b for a, b in zip(x, v, strict=True))
                            )
                        )
                    )
                    == 6 - sum(bool(t) for t in weave_net.array(7, v, 0))
                    for v in weave_net.directions(7)
                )
            )

    def test_late(self):
        self.assertEqual(weave.late(7)["axis"], {8: 130, 10: 60})
        self.assertEqual(weave_support.boxes(7, (1, 1, 1)), {6: 72, 5: 36, 3: 12})

    def test_clifford(self):
        from sympy import Matrix

        a = self.archive("_support")["clifford"]
        v = Matrix(a["products"])
        self.assertEqual(v[:-1, :].rank(), 7)
        _, idx = v.T.rref()
        self.assertEqual(abs(v.extract(idx, [0, 1, 4, 5, 10, 11, 14, 15]).det()), 1)
        self.assertEqual(Matrix(a["period"]) ** 2, -Matrix.eye(4))


if __name__ == "__main__":
    unittest.main()
