"""Price-control identities from complete four-row assignment classes."""

from collections import Counter
from itertools import product
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftysix._replyfaces import prices
from composition.fiftysix.partitionreply import orders


def canonical(s):
    d = {}
    return "".join(str(d.setdefault(c, len(d))) for c in s)


def winner(policies, weights):
    return min(sum(v * a for v, a in zip(w, weights, strict=True)) for w in policies)


class Assignment(TestCase):
    def test_partition(self):
        data = past(56, "partitionreply")
        listed = {w for _, _, _, G in data["families"] for w in G}
        # Generate all words with up to 6 letters and rename in order of appearance.
        full = {canonical(w) for w in product(range(6), repeat=6)}
        self.assertEqual(full, listed)
        self.assertEqual(len(full), 203)
        self.assertEqual(sum(len(G) for p, q, t, G in data["families"] if p), 58)
        self.assertEqual(sum(len(G) for p, q, t, G in data["families"] if q), 20)
        self.assertEqual(
            Counter(t[0] for _, _, t, G in data["families"] if t for _ in G),
            {"5/2": 20, "8/3": 24, "3": 4},
        )

    def test_traffic(self):
        # Re-evaluate the independent formulas at exact endpoints and one point beyond.
        for p, q, t, G in past(56, "partitionreply")["families"]:
            for w in G:
                C, A = prices(tuple(w))
                for W, expected in [
                    ((12, 1, 1), p),
                    ((6, 1, 1), False),
                    ((2, 11, 4), False),
                    ((1, 6, 2), q),
                    ((1, 30, 10), q),
                    ((8, 20, 8), False),
                    ((1, 3, 1), bool(t and t[1] != "3" and t[0] != "3")),
                ]:
                    self.assertEqual(winner(C, W) > winner(A, W), expected, (w, W))
                self.assertIn(canonical(w[i] for i in (5, 4, 2, 3, 1, 0)), G)

    def test_neither_extreme(self):
        C, A = prices(tuple("001231"))
        self.assertIn((32, 9, 9), A)
        self.assertIn((33, 12, 0), C)
        self.assertIn((38, 8, 6), C)
        for t in (0, 32, 33, 36, 49):
            self.assertEqual(
                winner(C, (12, t, 12)) > winner(A, (12, t, 12)), 32 < t < 36
            )

    def test_independent_minima(self):
        q = orders(4)
        for p, r, t, G in past(56, "partitionreply")["families"]:
            labels = tuple(map(int, G[-1]))
            C, A = prices(labels)
            for i, W in enumerate(((12, 1, 1), (1, 64 * 114, 114), (0, 1, 0))):
                v = q(labels, i)[0]
                self.assertEqual(min(v[:3]), winner(C, W))
                self.assertEqual(min(v[:3] + [v[4]]), winner(C + A, W))
