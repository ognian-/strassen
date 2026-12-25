"""Independent substitution counts from the two actual marked walks."""

from fractions import Fraction as F
from itertools import product
from unittest import TestCase

from composition.fiftyfour._markcells import cells
from composition.fiftyfour._marks import eliminate
from composition.fiftyfour.common import past
from composition.fiftyfour.gatesteps import limit, winners


def actual(T):
    A, B = T
    G = next(
        g
        for p, g in past(54, "marktrees")["traces"]
        if (len(p[0]), len(p[1])) == (len(A), len(B))
    )
    for u, v, fee, _, W in G:
        x = {k for k, j in enumerate(u) if j != 9 and j != A[k]}
        y = {k for k, j in enumerate(v) if j != 9 and j != B[k]}
        yield (
            fee,
            len(x),
            len(y),
            len(x & y & set(range(len(W)))),
            u.count(9),
            v.count(9),
        )


class TestBills(TestCase):
    def test_old(self):
        for i, (p, G) in enumerate(past(54, "marktrees")["traces"]):
            B = tuple(actual(p))
            self.assertEqual(len(B), [3, 1, 24][i])
            for x, y, z in product([0, 5, 21], repeat=3):
                answer = [437, 529, min(406 + 2 * (x + z), 409 + x + z)][i]
                for a, _ in winners(B, (x, y, z, 0, 2)):
                    self.assertEqual(a, answer)

    def test_tied(self):
        for a, b, x, J, _ in past(54, "gatefront")["bills"]:
            B = tuple(actual([list(map(int, p)) for p in (a, b)]))
            self.assertEqual(J, winners(B, x))
            C, *_ = cells(B)
            self.assertIn((*[sum(1 << j for j in v) for q, v in J], int(x[2] > 0)), C)
        self.assertEqual(limit(tuple(actual([[5, 0, 7], [0, 1]]))), 33)
        self.assertEqual(limit(tuple(actual([[1, 0, 7], [8, 0]]))), 30)

    def test_open_boundaries(self):
        B = tuple(actual([[1, 8, 7], [0, 8]]))
        for A, Bill in product(
            [F(1), F(30), F(301, 10), F(31), F(70)], [F(1), F(2), F(31), F(32), F(40)]
        ):
            x = min(A, Bill)
            Y = winners(B, (A - x, Bill - x, x, 0, 0))
            self.assertEqual(Y[1][0] < Y[0][0], A > 30 and A - 29 < Bill < 2 * A - 30)
        self.assertFalse(eliminate([(0, -1, 0)], False, 2)[0])
        self.assertIsNone(eliminate([(0, -1, 0)], True, 2)[0])
        self.assertIsNone(eliminate([(-1, 1, 1), (0, -1, 0), (0, 0, -1)], False, 2)[0])

    def test_all(self):
        C = past(54, "markcells")
        self.assertEqual(sum(r["audit"]["requests"] for r in C), 42120)
        self.assertEqual(C[-1]["both"], [[0, 1596], [1, 2218]])
        Q = past(54, "gatefront")
        self.assertEqual(
            [len(Q[q]) for q in ["third", "both_only", "new"]], [42, 75, 1]
        )
        self.assertEqual(Q["new"][0], [[5, 8, 7], [0, 8]])
        self.assertEqual(
            sum(w for (i, u), w in past(54, "gatesteps")["unique"] if u), 2218
        )
