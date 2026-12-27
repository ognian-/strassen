from bisect import bisect_right
from fractions import Fraction as Q
from itertools import accumulate
from unittest import TestCase

from composition.fiftyfive.addresslaw import SHIFT, fresh, lifetime
from composition.fiftyfour.blockfees import alphabetic
from composition.fiftyfour.common import past


def read(words):
    src = iter(words)
    depths = []

    def visit(i):
        bit = next(src)
        if bit == "1":
            visit(i + 1)
            visit(i + 1)
        else:
            depths.append(i)

    visit(0)
    assert next(src, None) is None
    return depths


def compare(H, x):
    n = sum(H)
    S = list(accumulate(H, initial=0))
    v, w = x.numerator, x.denominator
    index = [r for r, z in enumerate(H) for _ in range(z)]
    best = 10**100
    for cut in S[1:-1]:
        M = [
            [(n - cut) * (8 * w - 7 * v) * h for h in H],
            [cut * (8 * w - 7 * v) * h for h in H],
        ]
        for i in range(n):
            for d in SHIFT:
                M[int(i < cut)][index[(i + d) % n]] += v * n
        best = min(best, sum(alphabetic(z)[0] for z in M))
    return Q(alphabetic(H)[0], n) - Q(best, 8 * w * n * n)


class AddressLaw(TestCase):
    def test_middle(self):
        old = past(54, "twosizes")[0]
        H = [z[0] for z in old[-1][-1]]
        exact = past(55, "addresslaw")["files"][0]
        c, x, fee, *data = exact["competition"]
        self.assertEqual(Q(c), compare(H, Q(x)))
        if data:
            h, y, b, a = data
            self.assertEqual(compare(H, Q(y)) - Q(exact["extra"], h), Q(a))
            self.assertLessEqual(Q(b), Q(fee))
            self.assertLess(Q(fee), Q(a))
        self.assertEqual(lifetime(3, Q(1, 2)), 7)

    def test_direct(self):
        p = past(55, "addresslaw")
        self.assertEqual(p["saving"], 2336)
        for j, (r, b) in enumerate(zip(p["files"], past(54, "twosizes"), strict=True)):
            n, k = r["size"]
            ends = list(accumulate(z[0] for z in b[-1][-1]))
            self.assertEqual(n, ends[-1])
            for row in r["rows"]:
                t = [read(v) for v in row["trees"]]
                self.assertEqual([len(x) for x in t], [k, k])
                start, data = fresh(55312, j, n, row["quarter"])
                ids = [bisect_right(ends, x) for x in [start, *data]]
                count = sum(
                    t[int(ids[i] >= row["cut"])][ids[i + 1]] for i in range(len(data))
                )
                self.assertEqual(count, row["fresh"][1][1])
