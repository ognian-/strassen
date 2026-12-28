"""Physical crossings, multiplication, gauge changes and seam controls."""

import unittest
from fractions import Fraction as Q
from itertools import pairwise

from composition.lv_pilot import holonomy
from composition.lvi_pilot import transport as m


class TransportTests(unittest.TestCase):
    def test_sites_and_crossings(self):
        for word in m.WORDS:
            labels, positions = holonomy.path(word)
            self.assertEqual(len(labels), 33)
            self.assertEqual(m.path(word), list(positions))
            for j, letter in enumerate(word):
                ps = positions[4 * j : 4 * j + 5]
                expected = (
                    [m.I, m.I, m.A, m.I] if letter == "A" else [m.I, m.B, m.I, m.I]
                )
                self.assertEqual([m.edge(p, q) for p, q in pairwise(ps)], expected)
            self.assertEqual(m.edge(*positions[-2:]), m.I)
            for p, q in pairwise(positions):
                self.assertEqual(m.compose(m.edge(q, p), m.edge(p, q)), m.I)

        for w in m.WORDS:
            h, _ = m.experiment(w, False)
            for g in (m.A, m.B):
                self.assertEqual(m.compose(h, g), m.compose(g, h))
            for i in range(len(w)):
                k = m.I
                sites = m.path(w[i:] + w[:i])
                for p, q in pairwise(sites):
                    k = m.compose(m.edge(p, q), k)
                self.assertEqual(k, h)

    def test_square_outside_g2(self):
        # Swap e3 and e4, changing the sign-independent associator norm.
        g = (1, 2, 4, 3, 5, 6, 7)
        self.assertFalse(m.automorphism(g))
        e = m.E
        x = tuple(range(8))
        for c in e:
            y = m.act(g, x)
            x = m.add(m.mul(x, x), c)
            self.assertEqual(m.act(g, x), m.add(m.mul(y, y), m.act(g, c)))
        self.assertEqual(m.seam(e[3], e[1], e[2], e[0], False)[0], 0)
        self.assertEqual(m.seam(e[4], e[1], e[2], e[0], False)[0], 4)

    def test_gauge_and_seam(self):
        def frame(p):
            k = (p[0] + 3 * p[1]) % 4
            return (m.compose(m.C, m.B), m.B, m.C, m.I)[k]

        for w in m.WORDS:
            for quadratic in (True, False):
                h, readings = m.experiment(w, quadratic)
                k, changed = m.experiment(w, quadratic, frame)
                self.assertEqual(readings, changed)
                g = frame((0, 0))
                self.assertEqual(m.compose(k, g), m.compose(g, h))
                if h != m.I:
                    self.assertNotEqual(k, h)
                self.assertEqual(m.experiment(w + w, quadratic, frame)[0], m.I)

    def test_results(self):
        u, v = m.run()["trials"]
        self.assertEqual(u["signed_images"], list(m.I))
        self.assertEqual(v["signed_images"], [1, -2, -3, -4, -5, 6, 7])
        self.assertEqual(u["linear"], ["4", "17/4", "1/4"])
        self.assertEqual(v["linear"], ["4", "1/4", "17/4"])
        self.assertEqual(u["quadratic"], ["0", "89/8", "89/8"])
        self.assertEqual(v["quadratic"], ["16", "57/8", "89/8"])

    def test_associator_vector(self):
        e = m.E
        b = m.add(e[4], e[6])
        x = m.add(m.scale(Q(1, 2), e[0]), m.add(m.scale(-1, e[4]), e[6]))
        left = m.mul(m.mul(e[1], b), x)
        right = m.mul(e[1], m.mul(b, x))
        self.assertEqual(m.add(left, m.scale(-1, right)), m.scale(-4, e[3]))
        self.assertEqual(m.dot(m.mul(m.mul(e[1], b), x), e[3]), -2)
