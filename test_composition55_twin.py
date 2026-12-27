from itertools import combinations, product
from unittest import TestCase

from gmpy2 import mpq as Q

from composition.fiftyfive.twin import ROWS, both, joint, prior
from composition.fiftyfour._takeover import bank, dot, order
from composition.fiftyfour.gainchoice import at, curve


class PairEvents(TestCase):
    def test_denominator(self):
        K, A, _ = bank()
        for a, b in combinations(ROWS, 2):
            J = joint(a, b, 1, False)
            E = joint(a, b, 1, True)
            for t in (0, 15, 100, 1000):
                r = at(J, t)[0]
                v, h, *_ = at(E, t)
                self.assertLessEqual(v, r)
                u = both(a, b)[h]
                self.assertEqual(abs(dot(A[a], u)), abs(dot(A[b], u)))
                self.assertEqual(
                    v,
                    Q(
                        abs(dot(A[a], u)) - t * K[8][0] * max(0, u[1] - u[2]),
                        order(u, 1),
                    ),
                )
                for x, y in product(range(7), repeat=2):
                    z = (6, x, y)
                    self.assertLessEqual(
                        min(abs(dot(A[j], z)) for j in (a, b))
                        - t * K[8][0] * max(0, x - y),
                        r * order(z, 1),
                    )
        self.assertLess(
            at(joint(23, 35, 1, False), 0)[0],
            min(at(curve(j, 1), 0)[0] for j in (23, 35)),
        )

    def test_info(self):
        d = prior()
        (a, b), (c, e) = d["scores"]
        self.assertGreater(a, b)
        self.assertGreater(e, c)
        self.assertLess(abs(10**18 * (e - c) / (a - b + e - c) - d["threshold"]), 1024)
        self.assertEqual(max(min(a, c), min(b, e)), min(max(a, b), max(c, e)))

    def test_both_needed(self):
        # Among the two equal-gain tied readings, this pair alone forces a
        # more expensive origin than either reading separately.
        J = joint(15, 26, -1, False)
        for t in (30, 50):
            w, i, *_ = at(J, t)
            z = both(15, 26)[i]
            A = bank()[1]
            self.assertEqual(abs(dot(A[15], z)), abs(dot(A[26], z)))
            self.assertLess(w, min(at(curve(j, 1, "minus"), t)[0] for j in (15, 26)))
