"""Independent physical checks on the closed movement certificates."""

import unittest
from collections import Counter
from itertools import permutations

from sympy import Matrix

from composition.fiftyseven._traces import ideals, least
from composition.fiftysix import itinerary as it
from composition.fortyseven.common import past


def manual(m, w):
    p = list(range(2 * m))
    peak = 0
    rows = it.setup(m)[3]
    H = []
    for i in w:
        assert 0 <= i < len(p) - 1
        p[i], p[i + 1] = p[i + 1], p[i]
        peak = max(peak, sum(x > y for j, x in enumerate(p) for y in p[j + 1 :]))
        values = {p[(i + j + 1) % (2 * m)] for j in range(m)}
        a = rows[sum(1 << j for j in values)]
        b = rows[sum(1 << j for j in set(p) - values)]
        assert all(x == (-1) ** m * y for x, y in zip(a, b, strict=True))
        H.append(a)
    assert p == sorted(p)
    return peak, H


class TestReturns(unittest.TestCase):
    def test_answers(self):
        a = past(57, "closing")
        for r in a["runs"]:
            m = r["m"]
            if m <= 6:
                lower = {3: 2, 5: 10, 6: 6}[m]
            else:
                lower = 42 if m == 8 else 32 if r["cap"] < 13 else 30
            self.assertEqual(
                r["status"],
                "excluded"
                if r["price"] < lower
                else "complete"
                if r["mode"] & 16
                else "attained",
            )
            if "witness" in r:
                w = r["witness"]
                peak, H = manual(m, w["word"])
                self.assertEqual(w["height"], peak)
                self.assertLessEqual(peak, r["cap"])
                self.assertEqual(len(w["word"]), lower)
                self.assertEqual(w["index"], 1)
                self.assertEqual(
                    abs(Matrix([H[i] for i in w["dates"]]).det(method="domain-ge")), 1
                )
        self.assertEqual(len(a["control"]["word"]), 32)
        self.assertEqual(manual(7, a["control"]["word"])[0], 10)

    def test_trace_equivalence(self):
        # The opposing swap commutes as a permutation but emits from
        # the same slot. A trace must keep the original relative order.
        m = 5
        w = (0, 5, 2, 2, 5, 0)
        self.assertNotEqual(least(m, w), least(m, (5, 0, 2, 2, 5, 0)))
        explicit = Counter(
            manual(m, v)[0] for v in set(permutations(w)) if least(m, v) == least(m, w)
        )
        end, dynamic = list(ideals(m, w))[-1]
        self.assertIsNone(end)
        self.assertEqual(explicit, dynamic)

    def test_reversal(self):
        for rec in past(57, "closing")["runs"]:
            if rec["status"] == "complete":
                for w in rec["roots"]:

                    def multiset(u, m=rec["m"]):
                        h, G = manual(m, u)
                        return h, Counter(min(a, tuple(-v for v in a)) for a in G)

                    self.assertEqual(multiset(w), multiset(w[::-1]))


class TestOrigins(unittest.TestCase):
    def test_detour(self):
        board = past(57, "origins")["7"]
        self.assertEqual(board["by_peak_index"], [[13, 1, 265728]])
        self.assertEqual(board["proper_ideals"], 1128)
        self.assertEqual(board["full"], [])
        data = board["detour"]
        word = data["word"]
        peak, H = manual(7, word[1:] + word[:1])
        self.assertLessEqual(peak, 13)
        self.assertEqual(Matrix(H).rank(), 21)
        self.assertFalse(any(Matrix(H) * Matrix(data["primitive"])))
        x, y = data["proofs"]
        self.assertEqual(y["word"], x["word"][1:] + x["word"][:1])
        for r in (x, y):
            peak, H = manual(7, r["word"])
            self.assertEqual(peak, 13)
            self.assertEqual(
                abs(Matrix([H[j] for j in r["dates"]]).det(method="domain-ge")), 1
            )
        self.assertEqual(
            sum(
                a * b for a, b in zip(H[data["at"] - 1], data["primitive"], strict=True)
            ),
            -1,
        )
