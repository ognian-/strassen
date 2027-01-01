"""Odd first-return count and the three interval placement."""

from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyseven.choicesbase import past
from composition.sixtytwo import aperture as a


class Aperture(TestCase):
    def test_odd(self):
        for n in range(3, 8):
            for step in range(1, n):
                for word in product((False, True), repeat=n):
                    if not any(word) or all(word):
                        continue
                    k = sum(
                        x and not y
                        for x, y in zip(word, word[1:] + word[:1], strict=True)
                    )
                    gaps = {
                        next(j for j in range(1, n + 1) if word[(i + j * step) % n])
                        for i in range(n)
                        if word[i]
                    }
                    self.assertLessEqual(sum(g % 2 for g in gaps), 2 * k)
        self.assertEqual([p["masses"][6:8] for p in a.reversal()], [[3, 2], [1, 0]])

    def test_sharp(self):
        D = past(62, "aperture")["inverse"]
        C = Q(4 * 5**13, 3 * 49 * 2**11) - Q(1, 3)
        for row, eta in zip(D, [Q(0), 1 / C], strict=True):
            self.assertEqual(a.sharp(eta), row)
            for record in row["charts"]:
                L = record["masses"]

                def return_root(t, r=record):
                    y = [r["n"], 0]
                    for x in r["trace"][:t]:
                        y.append(Q(x - r["n"] - 2 * y[-1], 5))
                    p = y[-1] - 2 * y[-2] + y[-3]
                    return p / (Q(12, 5) if t == 1 else Q(49, 25) * Q(2, 5) ** (t - 2))

                self.assertEqual(min(return_root(t) for t in range(1, 14, 2)), L[0])
        self.assertEqual(D[0]["difference"][:13], [0] * 12 + [100352])
        self.assertEqual(
            D[1]["difference"][:13], [25088 * (-1) ** j for j in range(13)]
        )

    def test_contact(self):
        d = past(62, "aperture")
        self.assertEqual(a.multiplication(), d["claim"])
        self.assertEqual(a.contact(), d["rotation"])
        self.assertEqual(d["step"]["stages"], [3161, 6400])
        taps = d["one_change"][0]["taps"]
        self.assertEqual(taps["early"][0][:2], [5, 10])
        self.assertEqual(taps["stable"][0][:2], [5, 12])
        self.assertEqual(taps["parallel"][0][:2], [11, 30])
        self.assertEqual(taps["announced"][0][:2], [10, 22])
