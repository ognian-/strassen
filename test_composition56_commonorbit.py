"""Independent character sums and all physical common-orbit witnesses."""

import unittest

from composition.fiftysix import commonorbit as C
from composition.fortyseven.common import past


def literal(w):
    n = len(w)
    return sum(
        bool(sum((-x if (u & j).bit_count() % 2 else x) for j, x in enumerate(w)))
        for u in range(n)
    )


class TestCommonOrbit(unittest.TestCase):
    def test_orders(self):
        z = past(56, "commonorbit")
        words = C.transfers()["labels"]
        for m, rows in ((32, z["raw"]), (64, z["cycled"])):
            self.assertEqual(len(rows), 11 if m == 32 else 42)
            for j, D, style, _, F, S, a, b, order in rows:
                self.assertEqual(sorted(order), list(range(2 * m)))
                self.assertEqual(
                    S,
                    sum(
                        (x ^ y).bit_count()
                        for x, y in zip(order, order[1:] + order[:1], strict=True)
                    ),
                )
                self.assertEqual(
                    F,
                    2
                    * sum(
                        (x ^ order[i ^ (1 << k)]).bit_count()
                        for i, x in enumerate(order)
                        for k in range(m.bit_length())
                        if not (i >> k & 1)
                    ),
                )
                self.assertEqual(bool(D), style == "square")
                for q, k in enumerate(C.LABELS):
                    L = C.signvec(words[k], j, m)
                    V = [0] * (2 * m)
                    for i, x in enumerate(L):
                        V[order[i]] = x
                        V[order[i + m]] = -x
                    self.assertLess(b[q], a[q])
                    if j in (0, 10, 24, 29):
                        self.assertEqual(literal(V), b[q])
                        self.assertEqual(literal(L), a[q])

    def test_combined(self):
        names = C.transfers()
        for name, words in names.items():
            n = 32 if name == "labels" else 8
            rank, pairs, unit = C.obstruction(words, n)
            self.assertEqual([rank, pairs, unit], [n, n * (n - 1) // 2, list(range(n))])
        self.assertEqual(C.obstruction(names["labels"], 64), [41, 190, []])
