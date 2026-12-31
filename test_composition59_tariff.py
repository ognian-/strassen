import unittest

from composition.fiftynine import tariff as t


class Tariff(unittest.TestCase):
    def test_cells(self):
        D = t.old(59, "tariff")
        for b, c, a, rows in D["front"]:
            self.assertEqual(len(rows), 21)
            self.assertEqual(a * c, 15169 * c - 177200 * b)
            self.assertEqual(
                min(
                    r[2] if len(r) == 3 else r[3] if r[4] is None else r[4]
                    for r in rows
                ),
                0,
            )
            if b:
                self.assertEqual(min(r[3] for r in rows if len(r) > 3), -88467809584)
        self.assertEqual([x[-1] for x in t.tags()], [54, 46, 54, 50, 42])

    def test_charts(self):
        A = [[[1, 1], [0, 1]], [[2, 1], [-1, 0]]]
        for (u, v), paid in zip(A, (7, 10)):
            inv = [[v[1], -u[1]], [-v[0], u[0]]]
            self.assertEqual(u[0] * v[1] - v[0] * u[1], 1)
            for i, z in enumerate([u, v]):
                self.assertEqual(7 + 3 * int(z[i] * inv[i][i] != 1), paid)
            self.assertEqual(sum((u[0], v[1])), 2)
            self.assertNotEqual(u[1], 0)
