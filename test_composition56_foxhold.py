import unittest

from gmpy2 import mpq as Q

from composition.fiftyfour._takeover import order
from composition.fiftysix.foxhold import G, clipped, first, hull, ledger, scale


class Compulsory(unittest.TestCase):
    def test_cells(self):
        S = hull({(1, 1, 1), (1, 0, 1), (1, 1, 0), (1, 0, 0), (2, 1, 1), (3, 0, 2)})
        self.assertEqual(len(S), 4)

    def test_protect(self):
        for a, b in [(23, 35), (35, 23)]:
            s, r, t = 1, -1, Q(100)
            A, B, M, h, hits = scale(a, b, s, r, t)
            self.assertGreater(h, 0)
            d, _ = first(a, b, A, B, M, h, hits)
            z = h * (1 - Q(1, 2**64))
            e, _, _ = clipped(a, b, s, r, t, 1 / z, A, B)
            self.assertEqual(M - e, (h - z) * d)
            for k in (1, 2):
                g = k / h
                n, _u, _ = clipped(a, b, s, r, t, g, A, B)
                self.assertEqual(n == M, k == 1)
                for x in range(5):
                    for y in range(5):
                        v = (4, x, y)
                        d = min(order(v, 3), max(order(v, 4), g * G(v, a, s, t)))
                        self.assertLessEqual(G(v, b, r, t), d * n)

    def test_bans(self):
        G = ledger()
        self.assertEqual(len(G), 15)
        self.assertEqual({e[0] for e in G}, {90, 91, 92, 98, 99, 100})
