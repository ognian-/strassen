from math import comb
from unittest import TestCase

from sympy import eye, zeros

from composition.lvii_pilot.gln.k3lattice import (
    assemble,
    disc,
    kummer,
    profile,
    summary,
    tensor,
    y,
)


class TestOrderThree(TestCase):
    def test_signed_norm(self):
        for f, r, u in [(y, 14, 4), (kummer, 10, 6)]:
            N, t = f()
            self.assertEqual(N.det(), -144)
            for p, k in [(2, 4), (3, 2)]:
                K, H, T = disc(N, t, p)
                self.assertEqual(K.cols, k)
                self.assertNotEqual(H.det() % p, 0)
                if p == 3:
                    self.assertEqual(T, eye(2))
                else:
                    self.assertEqual((eye(k) + T + T * T) % 2, zeros(k))
            B, a, _ = assemble(N, t)
            self.assertEqual(B.det(), -1)
            self.assertEqual(summary(B, a), summary(B, a * a))
            self.assertEqual(summary(B, a)["rank"], r)
            self.assertEqual(summary(B, a)["units"], u)

    def test_exterior(self):
        for a, f in [(4, 10), (6, 4)]:
            for n in range(23):
                v = profile(a, f, n, "exterior")
                self.assertEqual(sum(v.values()), comb(22, n))
                self.assertEqual(v, profile(a, f, 22 - n, "exterior"))
            self.assertEqual(
                profile(a, f, 22, "exterior"), {"units": 0, "threes": 1, "zeros": 0}
            )
            self.assertEqual(profile(a, f, 2, "tensor")["threes"], f * f)

    def test_interlacing(self):
        _, w = tensor()
        self.assertEqual((eye(4) + w + w * w), zeros(4))
        for f in [y, kummer]:
            N, t = f()
            L = summary(N, t)
            B, s, _ = assemble(N, t)
            H = summary(B, s)
            self.assertEqual(H["rank"], L["rank"])
            self.assertEqual(H["units"], L["units"] + 2)
