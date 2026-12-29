from unittest import TestCase

from composition.lvii_pilot.gln.k3graph import (
    Jet,
    constants,
    cubic,
    forward,
    invariants,
    inverse,
    poly,
    roundtrips,
    short,
    unshort,
)


class TestBirational(TestCase):
    def test_graph(self):
        def j(t):
            return Jet(61, t)

        a, d, h = map(j, [2, 27, 7])
        p, q, r, s = map(j, [2, 21, 2, 24])
        A = invariants(p, q, r, s)
        row = forward(a, d, h, A)
        self.assertEqual(row, (13, 45, 18))
        self.assertEqual(inverse(a, d, h, row), A)
        self.assertEqual(invariants(q, p, s, r), A)
        z = (d - 1) / 2
        self.assertEqual(invariants(z * p, z * z * q, z * r, z * z * s), A)
        self.assertNotEqual(invariants(z * p, z * z * q, r, s), A)
        with self.assertRaises(AssertionError):
            forward(a, d, h + 1, A)

    def test_root_fields(self):
        self.assertFalse(roundtrips(7, 2))
        self.assertEqual(len(roundtrips(61, 2, 1)), 6)
        self.assertEqual(len(roundtrips(61, 11, 1)), 4)
        self.assertEqual(constants(Jet(61, 11))[1], 0)

    def test_inverse(self):
        j = Jet(31, 2, 1, 1)
        w = Jet(31, 5, 6, 9)
        c0 = (j * j, j - 1, 2 * j, 3 * j, 0)
        q = (*c0[:4], w * w - poly(c0, j))
        self.assertEqual(poly(q, j), w * w)
        self.assertEqual(unshort(*short(j, w, q, j), q, j), (j, w))

    def test_cubic(self):
        for p in (7, 13, 19, 31, 37, 43):
            cubes = {x**3 % p for x in range(1, p)}
            for a in range(2, p - 1):
                c = constants(Jet(p, a))[1]
                roots = [x for x in range(p) if cubic(x, c) == 0]
                self.assertEqual(
                    len(roots), 3 if (a - 1) * pow(a + 1, -1, p) % p in cubes else 0
                )
