"""Independent physical paths and integer repair on the smaller sectors."""

import unittest
from collections import Counter

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyseven import ticket
from composition.fortyseven.common import past


class TestTicket(unittest.TestCase):
    def test_histories(self):
        for b, other in zip(
            past(57, "ticket")["boards"], past(57, "twobases"), strict=True
        ):
            m = b["m"]
            d, letters, _, _, G = ticket.graph(m, b["cap"])

            def history(w, m=m, G=G, b=b):
                p = list(range(2 * m))
                dates = []
                for j in w:
                    i = tuple(p)
                    p[j], p[j + 1] = p[j + 1], p[j]
                    self.assertLessEqual(
                        sum(a > b for h, a in enumerate(p) for b in p[h + 1 :]),
                        b["cap"],
                    )
                    self.assertNotEqual(i, tuple(p))
                _, _, _, dates = ticket.replay(G, w, 0)
                return p, dates

            def protected(w, letters=letters, d=d, history=history):
                _, hh = history(w)
                hh = [letters[j] for j in hh if j >= 0]
                return all(
                    hermite_normal_form(Matrix(hh[:i] + hh[i + 1 :]).T) == eye(d)
                    for i in range(len(hh))
                )

            for word, _, tail in other["collisions"]:
                self.assertTrue(protected(word + tail))
            if m == 5:
                a, x = other["collisions"]
                self.assertEqual(history(a[0])[0], history(x[0])[0])
                self.assertNotEqual(len(a[2]), len(x[2]))
                if b["cap"] == 5:
                    k, key, paths = other["first"][0]
                    self.assertEqual(k, 9)
                    u, v = paths
                    self.assertEqual([len(path[-1]) for path in paths], [2, 0])
                    X, A = history(u[0])
                    Y, B = history(v[0])
                    self.assertEqual(X, Y)
                    self.assertEqual(key[1:3], [23, 30])
                    for j in range(5):
                        self.assertEqual(A.count(j), B.count(j))
                    self.assertFalse(protected(u[0]))
                    self.assertTrue(protected(v[0]))
                    self.assertTrue(protected(u[0] + u[-1]))
                    for l in G[u[1]]:
                        self.assertFalse(protected(u[0] + [l]))
            for closed in range(2):
                mode = b["modes"][closed]
                self.assertEqual(mode["initial"][0], len(other["travel"][closed][0]))
                for k, _, regret, u, clients in mode["disclosure"]:
                    self.assertEqual(k, len(u))
                    self.assertEqual(len(clients), 3)
                    for j, (p, w) in enumerate(clients):
                        self.assertLessEqual(k + len(w), p + regret)
                        P, T = history(u + w)
                        if closed:
                            self.assertEqual(P, sorted(P))
                        if j == 2:
                            self.assertTrue(protected(u + w))
                        else:
                            V = Matrix([letters[l] for l in T if l >= 0])
                            self.assertEqual(V.rank(), d)
                            if j:
                                self.assertEqual(hermite_normal_form(V.T), eye(d))

    def test_independent_bills(self):
        for b in past(57, "ticket")["boards"]:
            tasks = b["targets"]
            for j in range(4):
                opts = b["modes"][j]["strategies"]
                for i, (fee, w) in enumerate(opts):
                    self.assertEqual(fee, sum(x >= 0 for x in w))
                    self.assertEqual(Counter(w)[-2], Counter(w)[-3])
                    self.assertTrue(j == 2 or -1 not in w)
                    self.assertTrue(j == 3 or min(w) >= -1)
                    s, t, _, cost = tasks[i]
                    self.assertEqual(t & s, t)
                    self.assertEqual(cost, s.bit_count() + t.bit_count())
