"""Independent finite tests for both phase experiments."""

import unittest
from collections import Counter
from math import comb

from composition.fiftyseven import gainbox, gainfamily, gainprojection, jetslip
from composition.fiftyseven.thirdphase import pair
from composition.fiftysix import gainlaw, sixthjet


class TestPhaseGraphs(unittest.TestCase):
    def test_nodes(self):
        for u in range(3, 9):
            beta = gainlaw.phase(*gainprojection.source(u), 64)
            r = u // 2 + 1
            q = 1 << (2 * r)
            # Direct bit projection of the two-base geometric sum.
            weights = [(2**i - beta**i) // (2 - beta) % q for i in range(1, 2 * r + 2)]
            nodes = {0}
            for w in weights:
                nodes |= {(x + w) % q for x in nodes}
            self.assertEqual(len(nodes), (4 if u % 2 else 3) << (r - 1))
            self.assertEqual(len({x % (q // 2) for x in nodes}), 1 << r)

    def test_empirical(self):
        for k in (3, 5):
            for b in (-2, 6):
                basis = gainbox.full(k, b)
                self.assertIsNotNone(gainfamily.certify(k, basis, b, 4))
                self.assertEqual(sum(basis[1]), 24 if k == 3 else 164 - int(b == 6))
                for shift in (-5, 3):
                    self.assertEqual(basis[1], gainbox.full(k, b + 16 * shift)[1])
        self.assertIsNone(gainfamily.certify(5, gainbox.full(5, -2), 6, 4))

    def test_polynomial_rows(self):
        # Check the whole lifted row by substitution, including both appends.
        a = gainfamily.initial(4, [8, 41], -2, 4, 22)
        q = 1 << 22
        for t in (0, -1, 101):
            for i, x in enumerate((8, 41, 0, 16, 17, 82, 83)):
                y = sum((-2 + 16 * t) ** j for j in range(8) if x >> j & 1)
                self.assertEqual(
                    [
                        sum(int(v) * t**j for j, v in enumerate(f)) % q
                        for f in a[:, i, :].T
                    ],
                    [x**l * y**b % q for l in range(4) for b in range(4)],
                )

    def test_blocks(self):
        for h in (2, 3, 7, 23):
            q = 2 * h
            for i, w in enumerate(pair(6 * h)):
                r = [q - 3, q - 2 + i, q - 1 - i]
                self.assertEqual(
                    w[-3:] + w[:-3], "".join("DNNEED" + "DNE" * c for c in r)
                )
                x = 0
                T = Counter()
                for c in w[-3:] + w[:-3]:
                    T[x] += 1
                    x += sixthjet.DIGIT[c]
                self.assertEqual(T, Counter({0: 6 * q - 3, -1: 3 * q, -2: 3}))

    def test_substitute(self):
        # Composition in increasing order of the outer power, independent
        # of the panel's descending Horner implementation.
        for e in (-1, 0, 1):
            t = jetslip.local(e, 0, 17)
            g = jetslip.local(0, 1, 3)
            z = (0,) * 7
            p = (1,) + (0,) * 6
            for v in t:
                z = jetslip.plus(z, tuple(v * j for j in p))
                p = jetslip.times(p, g)
            self.assertEqual(z, jetslip.compose(t, g))
            self.assertEqual(
                jetslip.revert(z), jetslip.compose(jetslip.revert(g), jetslip.revert(t))
            )
            y = (0, 1, 1, 0, 0, 0, 0)
            self.assertEqual(
                jetslip.revert(y)[1:],
                tuple(
                    (-1) ** i * (comb(2 * i, i) // (i + 1)) % jetslip.M
                    for i in range(6)
                ),
            )
