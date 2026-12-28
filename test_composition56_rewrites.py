import json
import unittest
from pathlib import Path

from composition.fiftyfive.arrivalorders import hidden
from composition.fiftysix import rewrites as z
from composition.liv_pilot.branches import orthogonal


class Updates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path(__file__).parent / "artifacts" / "campaign56" / "rewrites.json"
        cls.rows = json.loads(p.read_text())["all"]

    def test_punctures(self):
        for b, row in zip(z.assignments(7), self.rows, strict=True):
            for m in [5, 6, 7]:
                old = [x for a in [range(7), b] for x in orthogonal(hidden(a, m), 7, m)]
                D = row["basis"] if m == 5 else [x[:m] for x in row["updated"]]
                for i in range(len(D)):
                    self.assertEqual(
                        z.reduce_rows(D[:i] + D[i + 1 :], 7), z.reduce_rows(old, 7)
                    )
            for i, j in enumerate(row["retained"]):
                self.assertEqual(row["updated"][i][:6], row["basis"][j] + [0])

    def test_breakpoints(self):
        for b, row in zip(z.assignments(7), self.rows, strict=True):
            C = list(map(tuple, row["tight_writes_basis"] or row["basis"]))
            V = z.reduce_rows(row["updated"], 7)

            def verify(C, steps, V=V, row=row):
                q = z.prices(V, C)
                self.assertEqual(q[0], steps)
                self.assertTrue(z.circuit(C))
                D = z.recode(V, q[-1])
                self.assertTrue(z.circuit(D))
                self.assertEqual(sum(bool(x[6]) for x in D), q[1][-1])
                self.assertEqual(
                    sum(bool(u) for c in C for u in c) + steps,
                    row["taps"] + sum(row["writes"]),
                )

            verify(C, 4)
            if row["intermediate"]:
                i, j, t = row["intermediate"]
                C[i] = z.add(C[i], C[j], t)
                verify(C, 5)

    def test_two_ratios(self):
        b = next(row for row in self.rows if row["ratios"] == 4)
        self.assertEqual(b["writes"], [2, 3])
        self.assertEqual(self.rows[0]["writes"], [4, 2])
