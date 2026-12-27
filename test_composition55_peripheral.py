"""Independent generator, phase and trajectory checks."""

import unittest
from itertools import product

from composition.fiftyfive import lostcut as L
from composition.fiftyfive import peripheral as P
from composition.fiftyfour._cutdata import rows
from composition.fiftyfour.basingaudit import act


class Meridian(unittest.TestCase):
    def test_artin(self):
        for t in product((1, 2, -1, -2), repeat=5):
            # Undo the final name restoration of the LIV routine.
            row = []
            for x in P.canonical(3):
                w, pos = act(x, t)
                row.append(
                    tuple((pos.index(abs(e)) + 1) * (1 if e > 0 else -1) for e in w)
                )
            cert = P.realize(tuple(row))
            self.assertIsNotNone(cert)
            self.assertEqual(act(P.X, t), act(P.X, cert))
        self.assertIsNone(P.realize(((1,), (-3, 2, 3), (3,), (-3, 4, 3))))

    def test_spellings(self):
        self.assertEqual(P.realize(((1, 1, -1),)), P.realize(((1,),)))
        self.assertEqual(P.realize(((1, -1, 1),)), P.realize(((1,),)))
        self.assertIsNone(P.realize(((1, 2),)))
        self.assertIsNone(P.realize(((),)))

    def test_path(self):
        self.assertEqual(act(P.X, (-3, -3))[0], P.Z)
        self.assertEqual(act(P.Z, (-2, -2))[0], P.Y)
        counts, records = P.analyze()
        self.assertEqual(counts["pure_separated"] + len(records), 438)
        for u, v, i, j, t in records:
            words = (P.X, P.Z, P.Y)
            self.assertEqual(act(words[i], t)[0], words[j])
            self.assertEqual(sorted(u), sorted(v))

    def test_erasures(self):
        for x in rows(9):
            if not x.s:
                continue
            for i in range(9):
                z = sum(1 / g for j, g in enumerate(x.g) if j != i)
                self.assertAlmostEqual(x.g[i], 1 / (x.s - z))
        # Equal literal final states for the three adversaries.
        row = L.triple(14)
        traces = []
        for j in (1, 7, 13):
            w = [int(k == j - 1 or k == j) for k in range(14)]
            state = row["y"]
            for bit in reversed(w):
                state, r = divmod(2 * state - bit, 1 + 2 * bit)
                self.assertEqual(r, 0)
            traces.append(state)
            for bit in w:
                self.assertEqual(state % 2, bit)
                state = (3 * state + 1) // 2 if bit else state // 2
            self.assertEqual(row["y"], state)
        self.assertEqual(len(set(traces)), 3)
