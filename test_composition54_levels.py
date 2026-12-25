from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyfour import levels, speed
from composition.fiftyfour.common import past
from composition.fiftythree import spaced


class LevelTests(TestCase):
    def test_inverse(self):
        for m in range(1, 10):
            powers = [3**j for j in range(m + 1)]
            for bits in product(range(2), repeat=m):
                t = sum(bits)
                z = sum(
                    (1 << i) * 3 ** sum(bits[i + 1 :])
                    for i, b in enumerate(bits)
                    if b == 0
                )
                self.assertEqual(z, spaced.offset(bits) + (1 << m) - 3**t)
                for i, b in enumerate(bits):
                    self.assertTrue(levels.allowed(z, t, m - i, powers))
                    self.assertEqual(z % 2, 1 - b)
                    z, t = levels.advance(z, t, powers)
                self.assertEqual((z, t), (0, 0))

    def test_list(self):
        a = {r["seed"]: r for r in past(54, "levels")["paths"]}
        self.assertEqual(a[42]["levels"], [24, 25, 42, 43, 44, 45])
        self.assertEqual(a[1024]["levels"][-1], 1025)
        for k, r in a.items():
            w = next(z["W"] for z in past(53, "spaced")["examples"] if z["k"] == k)
            self.assertEqual(r["levels"], spaced.accepting(w, r["levels"][-1]))
            self.assertLessEqual(
                r["pool"]["steps"],
                r["measure"]["paired"][1] + r["measure"]["paired"][2],
            )
            self.assertEqual(r["levels"][1::2], [x + 1 for x in r["levels"][::2]])

    def test_cost(self):
        n, rows = past(54, "speed")["potential"]

        def p(i):
            return next(x for j, x in reversed(rows) if j <= i)

        self.assertEqual(
            (n, rows), (speed.table()[0], [list(z) for z in speed.table()[1]])
        )
        # Endpoints plus extremal roundoff, independently of the relaxation.
        for i in range(3, 541):
            for word in ("1", "01"):
                if word == "1" and i < 360:
                    d = int(i < 104) - 1
                elif word == "01" and i >= 156:
                    d = int(i >= 360)
                else:
                    continue
                h, l = Q(i, 100), Q(i + 1, 100)

                def image(t, w=word):
                    return 3 * t / 2 if w == "1" else 3 * (t - 1) / 4

                for j in range(
                    int(image(h) * 100), int(100 * (image(l) + Q(9, 4 * 3**15))) + 1
                ):
                    self.assertGreaterEqual(
                        p(i) - p(min(j, 540)), 32 * d + len(word) + 1
                    )
            if 104 <= i < 156:
                self.assertGreaterEqual(p(i) + 32, max(p(j) for j in range(3, 353)) + 3)

    def test_rates(self):
        a = past(54, "speed")
        for r in a["control"] + a["beam"]:
            n, u, v, idx, lag, G = r["meeting"]
            x, y = (spaced.walk(int(z), n) for z in (u, v))
            self.assertEqual(x[-1], y[-1])
            self.assertEqual((int(u) - int(v), idx, lag), (17, 6, 3))
            self.assertEqual(n + x[-1][1], r["ordinary"])
            self.assertTrue(Q(1, 2) < Q(G) * 2 ** r["bits"] <= 1)
            self.assertEqual(
                spaced.heights("".join(map(str, spaced.word(x))))[1], 70 + Q(G)
            )
        best = a["beam"][-1]
        self.assertEqual(levels.direct(best["word"]), [512, 513])
        self.assertEqual((best["ordinary"], best["bits"]), (6494, 873))
