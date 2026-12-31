from fractions import Fraction as Q
from unittest import TestCase

from composition.fortyseven.common import past


class Gains(TestCase):
    def test_exact(self):
        D = past(59, "gainsieve")["contact"]
        q = Q(past(58, "calibrations_fox")["price"])
        for a, b, hit, threshold, x, y, L, H in D["proof"]:
            self.assertEqual(Q(x), q * Q(L))
            self.assertEqual(Q(y), q * Q(H))
            self.assertLess(Q(x), Q(y))
            self.assertLess(Q(H) - Q(L), Q(1, 10**12))
            self.assertGreater(threshold, 1001 * 10**15)
        self.assertEqual(D["proof"][0][2], [27])

    def test_program(self):
        for key, V in past(59, "gainsieve")["programs"].items():
            self.assertGreaterEqual(len(V), 15 if key == "A" else 39)
            for s, U, inline, old, A, B in V:
                p = (len(s) - 2) // 9
                sizes = dict(U)
                self.assertEqual(inline, p + sum(sizes.values()))
                self.assertLessEqual(A[0], old)
                self.assertLessEqual(B[0], A[0])
                for k, parts, words in [A, B]:
                    self.assertEqual(sorted(j for g in parts for j in g), sorted(sizes))
                    self.assertEqual(
                        k,
                        p * len(parts).bit_length()
                        + p.bit_length()
                        + sum(h for h, t in words),
                    )
                    for group, (h, w) in zip(parts, words, strict=True):
                        self.assertGreaterEqual(h, max(sizes[j] for j in group))
                        if len(group) > 1:
                            self.assertEqual(h, len(w))
                for group, (h, w) in zip(A[1], A[2], strict=True):
                    self.assertTrue(all(h == sizes[j] for j in group))
