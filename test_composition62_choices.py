"""Independent endpoint, obligation, codebook and pricing checks for LXII."""

import unittest
from itertools import combinations, permutations
from math import factorial

from composition.fiftyeight.choicesoffset import move
from composition.fiftyfive.stopaddress import games
from composition.fiftysix._datescope import books, replay
from composition.fortyseven.common import past
from composition.sixtyone.choicescontact import WARM, K, initial


class ChoiceTests(unittest.TestCase):
    def test_equal_fees_and_missing_reading(self):
        rows = past(62, "choicespins")
        self.assertEqual(len(rows), 28)
        start = [0] * 8
        for _ in range(WARM):
            start = move(start, 1, K, 67)
        self.assertEqual([67 * x for x in initial()], start)
        for i, j, e, _which, records in rows:
            labels = list(range(1, 9))
            labels[i], labels[j] = labels[j], labels[i]
            for s, fees, v, w in records:
                x = [u * (s // 67) for u in start]
                for f in fees:
                    self.assertLess(0, 2 * f)
                    self.assertLess(2 * f, s)
                    x = move(x, f, K, s)
                self.assertEqual(x, v)
                self.assertEqual(move(x, s // 1000, K, s), w)
            (s, X, r, p), (t, Y, u, q) = records
            self.assertEqual(len(X), len(Y))
            self.assertEqual(t * sum(X), s * sum(Y))
            diff = [x * t - y * s for x, y in zip(r, u, strict=True)]
            self.assertEqual(
                [d for d in range(8) if sum(a * b**d for a, b in zip(diff, labels))],
                [e],
            )
            self.assertTrue(any(x * t != y * s for x, y in zip(p, q)))

    def test_all_permutations(self):
        shifts = past(62, "choicescorners")
        self.assertEqual([v[2] for v in shifts], [47] * 4 + [49] * 4 + [51] * 4)
        self.assertTrue(all(len(v[-1]) == 30 for v in shifts))
        good = 0
        for p in permutations(range(8)):
            if not any((p[j] - p[j + 1]) % 2 == 0 for j in range(6)):
                good += 1
                self.assertEqual((p[6] - p[7]) % 2, 1)
        self.assertEqual(good, 2 * factorial(4) ** 2)

    def test_saturated_calendars(self):
        self.assertEqual(
            [max(v) for v in past(62, "choicessparse")], [120, 120, 104, 84, 72]
        )
        sets = [
            (u, *[k for k in range(2, 6) if k != v]) for u in [0, 1] for v in [3, 4]
        ] + [(0, 1, 3, 4)]
        injections = [tuple(p) for x in sets for p in permutations(x)]
        for a, b in combinations(injections, 2):
            matches = {x for x, y in zip(a, b) if x == y}
            self.assertTrue(any(matches.isdisjoint([i, i + 1]) for i in [0, 2, 3, 4]))
        self.assertEqual(len(injections), 120)

    def test_honest_roots(self):
        a, b = past(62, "choicesfifth")
        self.assertEqual([len(a[-1]), len(b[-1])], [7, 3])
        for panel in [*a[3], *b[3]]:
            self.assertEqual(len(panel), 56)
            self.assertEqual({q[2] for q in panel[1::2]}, {1})
            self.assertLess(panel[-1][3], 125000000)
        self.assertEqual(
            [j for j, s, ok, *_ in a[3][-1] if not s and ok], [15, 22, 23, 25, 26, 27]
        )
        self.assertFalse(any(q[2] for q in b[3][0][::2]))
        actual = past(62, "choicesfix")
        if actual["tree"]:
            _sh, A, V, T = next(games())
            code = books([7] * len(A), [4] * len(A), 2)
            self.assertEqual(replay(V, A, actual["tree"], code, 2)[0], 16)

            def credit(i, j, remaining):
                if remaining <= 2 or T[j][0] < 0 or actual["tree"][i][0] < 0:
                    return 0
                x, a, b = actual["tree"][i]
                y, c, d = T[j]
                return int(x != y) + max(
                    credit(a, c, remaining - 1), credit(b, d, remaining - 1)
                )

            self.assertEqual(credit(0, 0, 9), 5)

    def test_walsh_costs(self):
        for mode, price, j, change, order, levels in past(62, "choicesadvice"):
            with self.subTest(mode=mode, j=j, change=change, order=order):
                got = [[x, y] for x, y, _ in levels]
                if mode == "exposed":
                    expected = (
                        [[68, 2], [71, 1]] if change else [[68, 3], [70, 2], [71, 1]]
                    )
                elif price == 8:
                    expected = [[66, 1]]
                else:
                    expected = [[70, 2 if change else 3], [72, 1]]
                self.assertEqual(got, expected)

    def test_audit_and_prices(self):
        d = past(62, "choicesdeadline")
        self.assertEqual(
            [d["supplier"][k][0] for k in ["activated", "fixed"]], [524, 536]
        )
        self.assertEqual(
            [sum(q[3] for q in row[-1]) for row in d["chords"]], [0, 0, 2, 15, 78, 350]
        )
        for h, m, (n, peak, w), early, other in d["routes"]:
            self.assertEqual([m, peak], [n - 23, 26])
            self.assertGreater(other[1], 26)
            if h > 15:
                self.assertEqual(early, [n, 30 if h % 2 else 26, w + 14])
        rel = past(62, "choicesrelay")
        self.assertEqual([m[0][0] for m in rel["menus"]], [2, 2, 4, 6, 6])
        self.assertEqual([m[1] for m in rel["menus"]], [[0, 15], [5, 10], [], [], []])
        for panel in (rel["scripts"], rel["loops"]):
            for gone in range(4):
                reader = {}
                for x, c in panel:
                    signals = tuple(
                        (2 * x[i] + x[j] == q)
                        for i, j, q in rel["menus"][2][0][2][0]
                        if gone not in (i, j)
                    )
                    self.assertEqual(reader.setdefault(signals, c), c)

    def test_runs_and_templates(self):
        tables = past(62, "choicesruns")
        self.assertEqual([x[-1] for x in tables["full"]], [96, 120, 120, 120])
        for h in range(3, 7):
            self.assertEqual(
                max(x[-1] for x in tables["runs"] if x[0] == h), 5 * 2 ** (h - 3)
            )
        q = past(62, "choicesperiod")
        self.assertEqual(len(q["word"]), 97)
        self.assertEqual(
            [(h, y[-1]) for h, y, *_ in q["rows"]],
            [(11, [20795, 26]), (12, [13917, 28])],
        )
        for h, y, *_ in q["rows"]:
            self.assertEqual(y[-1][-1], 3 * h - (2 * h) // 3)
        visit = past(62, "choicesactual")
        self.assertEqual(
            [t[:3] for t in visit["visits"]], [[15, 0, 0], [22, 0, 1], [22, 1, 1]]
        )
        self.assertEqual(visit["checks"][:3], [16, 154, 3978])

    def test_physical_reversals_and_selective_signs(self):
        table = past(62, "choicesreverse")
        self.assertEqual(
            [sum(z[i][1] for z in table["pairs"]) for i in (-2, -1)], [20, 24]
        )
        self.assertEqual([x[-1][-1] for x in table["repeats"]], [False] * 3)
        self.assertEqual([z[-3:] for z in table["returns"]], [[14, 6, 3]] * 16)
        prices = past(62, "choicesselect")
        for a, b in prices["survival"]:
            for bill, _, loss, tests in a + b:
                self.assertEqual(bill, 10 * loss + tests)
        self.assertEqual(
            [[x[2] for x in row[3:]] for row in prices["survival"][-1]],
            [[0, 10, 34, 44], [44, 34, 10, 0]],
        )
        self.assertEqual(
            [[v[0] for v in x["plans"][-2:]] for x in prices["signs"]],
            [[3161, 3148], [3038, 3038]],
        )

    def test_real_paths(self):
        d = past(62, "choicesdates")
        self.assertEqual(next(x[0] for x in d["dates"] if x[3]), 44)
        for t, price in zip([42, 43, 44], [8, 8, 9], strict=True):
            rows = d["dates"][t - 1][-1][1:]
            self.assertEqual(min(map(max, zip(*(r[-1] for r in rows)))), price)
        r = past(62, "choicesredate")
        self.assertFalse(r["viable"])
        self.assertEqual(
            [sum(t[i] for t in r["variants"]) for i in [4, 5, 6]], [14357, 5259, 59033]
        )
        # Advance the actual two-state word automaton level by level,
        # independently of the depth-first optimizer.
        d = past(62, "choicesshare")
        level = {(1, 1)}
        reached = set()
        for i in range(8):
            self.assertTrue(level)
            reached.update(level)
            level = {
                (q[-2], r[-2])
                for q in d["arcs"][0]
                for r in d["arcs"][1]
                if (q[0], r[0]) in level and q[1:5] == r[1:5]
            }
        self.assertFalse(level)
        self.assertEqual(len(reached), 38)
