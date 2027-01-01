import unittest
from itertools import product

from composition.sixty.renewgalleries import EYE, S, T, gallery, product_matrix
from composition.sixtyone import displacedmoves as d
from composition.sixtyone.calibrations import old


class MovesTest(unittest.TestCase):
    def test_actual_steps(self):
        W = old(61, "displacedmoves")["critical"]
        self.assertEqual([len(W[str(n)]) for n in range(5, 9)], [0, 0, 0, 4])
        for steps, opts in W["8"]:
            self.assertEqual(len(opts), 1)
            for m in (5, 6):
                H = gallery(m)
                for loss in range(8):
                    word = EYE
                    for j, a in enumerate(d.path(steps, loss)):
                        if j and j != loss:
                            command = (S, T)[int(steps[j - 1] * (-1) ** (j - 1) < 0)]
                            word = product_matrix(m, word, command)
                        self.assertEqual(word, H[a % (2 * m)])
                    for e in (1, -1):
                        z = set()
                        for b, a in zip(opts[0], d.path(steps, loss), strict=True):
                            z.add((b + e * a) % 5)
                        self.assertEqual(len(z), 5)

    def test_real_and_modular(self):
        r = old(61, "displacedmoves")
        self.assertEqual(len(r["twelve"]), 12)
        for m, t, p, x, y, z, w in r["twelve"]:
            self.assertIsNone(x[2])
            self.assertIsNone(w[2])
            self.assertEqual(z[1], 0)
            self.assertEqual(bool(z[2]), (m, t, p) in ((6, 11, 61), (6, 31, 59)))
            if (m, t, p) == (5, 11, 0):
                self.assertGreater(y[1], 0)
        self.assertEqual(
            {(f[3], f[4]) for f in r["prefix"]}, set(product((-1, 1), repeat=2))
        )
        self.assertEqual([len(v[2]) for v in r["real"]], [8, 3, 3, 1])
