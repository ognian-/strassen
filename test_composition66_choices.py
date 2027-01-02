"""Independent finite tests for LXVI delayed choices."""

from itertools import product
from unittest import TestCase

from composition.fortyseven.common import past


class Checks(TestCase):
    def test_calendar(self):
        rows = past(66, "choicesweeks")
        self.assertEqual(
            [x["private"] + len(x["repair"]) for x in rows], [26790, 35358, 39822]
        )
        self.assertEqual([bool(x["obstruction"]) for x in rows], [True, False, False])
        for r in rows:
            self.assertEqual(len(r["repair"]), len(set(map(str, r["repair"]))))
            for plan in r["repair"]:
                tags = set(dict(plan).values())
                self.assertTrue(all(i in tags or i + 1 in tags for i in range(6)))
        w = past(66, "choicesprefix")
        self.assertTrue(all(t is None for d, j, x, h, t, c in w if d == 8))

    def test_mate(self):
        raw = past(66, "choicesdeep")
        self.assertEqual([v[-1] for v in raw["decisions"]], [1, 0, 1])
        for w, x, y in raw["words"]:
            self.assertEqual((w & 63).bit_count(), 3)
            self.assertEqual(x, int(w < 64 or w >= 192 and not y))

        def replay(Q, w, e, x):
            if type(Q) is int:
                self.assertEqual(-Q - 1, x)
                return
            j, a, b = Q
            r = w >> j & 1
            replay((a, b)[r], w, e, x)
            if e:
                replay((a, b)[1 - r], w, e - 1, x)

        for c, d, a, b, z in past(66, "choicesmate"):
            for l, t, n, Q in z:
                if t > 2:
                    self.assertIn([c, d, a, b, l], [[1, 1, 1, 1, 0], [2, 2, 2, 2, 0]])
                for i, p in product(range(1, 16), range(2)):
                    k = (c - a if i & 3 else a) + (d - b if i & 12 else b) + l
                    if k <= 2 and i.bit_count() <= 2:
                        replay(Q, i + 16 * p, 2 - k, int(p and not (i & 3 and i & 12)))

    def test_retention(self):
        D = past(66, "choicesheld")
        self.assertEqual(len(D["terms"]), 57)
        self.assertEqual(sum(D["flag"]["linear"].values()), 255)
        U = past(66, "choicesunit")
        self.assertEqual(U["angles"]["gain"], 153)
        self.assertFalse(any(q[3] for q in U["demand"]))
        for t, r, X in past(66, "choicesregret"):
            if not r:
                self.assertEqual(
                    {max(p[2] for p in v) for v in X}, {26 if t == 42 else 27}
                )
        pre = past(66, "choicescommon")
        self.assertEqual(pre["steps"][0][1], 604)
        self.assertEqual(len(pre["joint"][1]), 11)
        self.assertEqual(pre["joint"][2], [])
        for h, k, e, d, t, m, n, *z in past(66, "choicesdisclose"):
            self.assertEqual(t, h + min(21 - h % 2 + e, 21 - k % 2 + d))
            self.assertLessEqual(m, e)
            self.assertLessEqual(n, d)

    def test_bills(self):
        from itertools import permutations

        Z = past(66, "choicesbill")
        self.assertEqual(Z["new"], [0] * 25)
        P = list(permutations(range(5)))
        bans = Z["result"][3]
        for order in permutations(range(1, 5)):

            def image(i, order=order):
                p = list(P[i])
                for j in order:
                    if p[j] < p[0]:
                        p[j], p[0] = p[0], p[j]
                return tuple(p)

            self.assertTrue(any(image(i) == P[j] for i, j in bans))
