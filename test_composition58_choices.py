"""Independent small certificates for the paid-choice chapter."""

import unittest
from fractions import Fraction
from functools import reduce
from itertools import combinations, pairwise
from operator import or_

from composition.fiftyeight.choicesrepair import paid
from composition.fiftyeight.choiceswindows import basis
from composition.fiftyseven.choicesbase import past


class Decisions(unittest.TestCase):
    def test_dictionary(self):
        p = past(58, "choicescover")
        self.assertEqual([x["sums"][0] for x in p["colors"]], [36, 30, 33])
        for case in p["colors"]:
            bills = case["bills"]
            for x, y, a, b in bills:
                self.assertEqual(len(x), len(y))
                self.assertEqual(reduce(or_, x), reduce(or_, a + b))
                self.assertTrue(all((u & sum(y)).bit_count() <= 1 for u in x))
            for i, j, (v, n, z) in case["inequalities"]:
                self.assertNotIn(v, (i, j))
                self.assertTrue(z or n > len(bills[v][0]))
        bad = [(k, d, r) for k, tape in enumerate(p["stock"]) for d, r, *_ in tape if r]
        self.assertEqual([(k, d) for k, d, r in bad], [(0, 43)])

    def test_priority(self):
        p = past(58, "choicesgates")
        self.assertEqual(len(p["priority"]), 28)
        for m in p["priority"]:
            for live, h, cap, _, F, (_, counts, witness) in m["panels"]:

                def act(row, F=F):
                    selected = 0
                    for bit in row:
                        if any(not ((selected | bit) & ~m) for m in F):
                            selected |= bit
                    return selected

                for a, b, word in witness:
                    i = word.index(a)
                    self.assertEqual(word[i + 1], b)
                    rev = word[:i] + [b, a] + word[i + 2 :]
                    self.assertNotEqual(act(word), act(rev))
        self.assertEqual(p["ordered"][-1], [[614, [690, 691], 163]])
        self.assertTrue(all(not row[-1] for row in p["adjacent"]))

    def test_six_failures(self):
        p = past(58, "choicesgates")["stock"][0][1]["paths"]
        self.assertFalse(p[0][-1])
        seq = p[1][-1][0][-1]
        run = peak = fail = 0
        for word in seq:
            lost = word[:2] not in ("Aa", "Bb", "DC")
            fail += lost
            run = (run + 1) * lost
            peak = max(peak, run)
        self.assertEqual((peak, fail, len(seq) - 1), (3, 6, 12))
        for a, b in pairwise(seq):
            j = next(i for i, t in enumerate(a) if t != b[i])
            self.assertEqual(a[:j] + a[j : j + 2][::-1] + a[j + 2 :], b)

    def test_repair(self):
        p = past(58, "choicesrepair")
        k, n, q = p["planes"][0]
        self.assertEqual((k, n), (1016, 2))
        for s in q:
            self.assertEqual([i + len(w) for i, w in s["caps"]], [35] * 6)
            for i, w in s["caps"]:
                for j, v in enumerate(s["persistent"]):
                    self.assertLessEqual(
                        v - sum(s["gaps"][z][0] <= j < s["gaps"][z][1] for z in w), i
                    )
        self.assertEqual(len(p["control"]["immediate"]), 80)
        intervals = [(0, 4, 0), (1, 3, 1), (0, 1, 2), (2, 5, 3)]
        sample = paid([1, 1, 0, 1, 0], intervals)
        for cap, s in sample["caps"]:
            truth = min(
                len(use)
                for k in range(5)
                for use in combinations(intervals, k)
                if max(
                    m - sum(a <= i < b for a, b, j in use)
                    for i, m in enumerate(sample["persistent"])
                )
                <= cap
            )
            self.assertEqual(len(s), truth)

    def test_marks(self):
        p = past(58, "choicesmark")
        self.assertEqual(p["gate"]["fixed"][0] - p["gate"]["activated"][0], 12)
        for i, x, T, roots, end in p["orders"]:
            if i >= 2:
                self.assertEqual(Fraction(x), Fraction(28, i + 3))
            if end:
                self.assertEqual(min(t for t, _ in roots), end[1])

    def test_delay(self):
        p = past(58, "choicesdelay")
        for family, n, q, result in p["capacities"]:
            for bound, (k, w) in enumerate(result):
                self.assertEqual(sum(w), k)
                self.assertLessEqual(max(w), q)
                E = (
                    [(i, (i + 1) % n) for i in range(n)]
                    if family == "cycle"
                    else [(0, i) for i in range(1, n)]
                )
                self.assertLessEqual(max(w[i] + w[j] for i, j in E), bound)
        self.assertIn(3, {r[-1] for _, _, rows in p["physical"] for r in rows})

    def test_window(self):
        p = past(58, "choiceswindows")["three"]
        words = p["words"]
        self.assertEqual([w.bit_count() for w in words], [5, 5, 5])
        self.assertEqual({m for m, *_ in p["answers"]}, {0, 2, 6, 7})
        for mask, cost, s in p["price"]:
            a = [
                tuple(v for k, v in enumerate(row) if mask >> k & 1)
                for row in p["response"]
            ]
            words_needed = len(set(a))
            self.assertEqual(1 if words_needed == 2 else 2, cost)
            if s:
                i, j = s[0]
                trace = [(v & ((1 << j) - (1 << i))).bit_count() for v in words]
                self.assertEqual(len(set(zip(trace, a))), len(set(trace)))
        C = basis(3, [(0, 1), (1, 2)])
        self.assertEqual(C[1], [0])
        self.assertTrue(all(S == [[0]] for _, S in C[2]))

    def test_stock(self):
        p = past(58, "choicesdebt")
        h = p["certificate"]
        self.assertEqual(h["paired"], [0, 0])
        self.assertTrue(h["visited"][-1])
        self.assertEqual(len({(x, y) for x, y, _, _ in h["double"]}), 150)
        self.assertEqual(
            len({tuple(sorted((x, y))) for x, y, _, v in h["double"] if v >= 0}), 35
        )
        visits = p["visits"]["visits"]
        self.assertEqual(len({x for _, x, l in visits}), 64)
        self.assertEqual(sum(l for _, x, l in visits), 2 * (374 - 65))

    def test_walsh_hull(self):
        for unit, exposed, k, reset, points in past(58, "choiceswalsh")["lists"]:
            for (n, t, *_), (m, d, _, fee) in pairwise(points):
                x = Fraction(fee)
                self.assertEqual(t + 2 * n * x, d + 2 * m * x)
                self.assertEqual(
                    t + 2 * n * x, min(r + 2 * i * x for i, r, *_ in points)
                )

    def test_calendar_controls(self):
        p = past(58, "choicesheader")
        s = p["paths"]
        self.assertEqual(len(s["anchors"]), 10)
        self.assertEqual(s["orders"], 105)
        for x, y, a, b in s["controls"]:

            def other(w):
                return [j for j, t in enumerate(w) if j == w.rfind(t)]

            self.assertEqual(other(x), other(y))
            self.assertEqual(sorted(x), sorted(y))
            self.assertTrue(any(u != v for u, v in zip(a, b, strict=True)))
        for _, letters, installed, runs in p["controls"]:
            self.assertEqual(len(installed), 7)
            for summary, tree, replay in runs:
                if not tree:
                    self.assertFalse(replay)
                    continue
                (headers, words, spent), d = replay
                self.assertEqual(len(letters), len(words))
                self.assertEqual(len(headers), 2)
                self.assertTrue(
                    all(
                        (a[1] ^ b[1]).bit_count() >= 3
                        for a, b in combinations(words, 2)
                    )
                )
                self.assertEqual(len({t for h, t in spent}), len(words))
                self.assertGreaterEqual(d[3], 1)

    def test_paid_preview(self):
        from composition.fiftyseven.choicespilots import SEQUENCE, pilot
        from composition.fiftysix.anglepick import expose

        p = past(58, "choicesreuse")
        self.assertEqual(len(p["draws"]), 16)
        self.assertEqual(len(p["scores"]), 34 * 14)
        self.assertEqual([row[-1] for row in p["old"]], [[5, 10], [1, 2]])
        for even, game in enumerate(p["tests"]):
            extra = p["extra"]
            if even:
                extra = [(i, [z[::2] + z[1::2] for z in chart]) for i, chart in extra]
            words = [pilot(c) for r in range(2) for c in expose(extra, r)]
            for loan in game["offers"]:
                j = loan["probe"]
                for w, row in zip(words, loan["checks"], strict=True):
                    self.assertEqual(row[2], int(j is not None and w[j] == "."))
                    if row[1]:
                        self.assertTrue(loan["reuse"])
                        self.assertEqual(SEQUENCE[j][1], 1)
                    self.assertGreaterEqual(row[10], 0)
                    self.assertLessEqual(row[10], row[7])

    def test_durable(self):
        p = past(58, "choicespost")
        self.assertEqual(len(p["lower"]), 8)
        self.assertEqual(len(p["roots"]), 240)
        self.assertEqual(sum(m for d, m in p["depth"]), 240)
        self.assertGreaterEqual(min(p["control"]), 10)
        for (i, k, z, b), n, cost, calls, total, peak, tree in p["lower"]:
            self.assertLessEqual(peak, cost)
            self.assertGreaterEqual(cost, 10)
            self.assertGreater(total, n)
            self.assertNotEqual(i // 2, k // 2)

    def test_graph_prices(self):
        from composition.fiftyeight.choicesoffset import compare

        p = past(58, "choicesoffset")
        self.assertEqual(len(p["graphs"]), 41)
        for mask, k in p["graphs"]:
            self.assertEqual(k[0], 0)
            self.assertEqual(k[-1], 12)
            self.assertGreaterEqual(k[2], 2 * k[1])
            self.assertEqual(k[3], k[1] + k[2])
        for k, r in p["catalogue"]:
            self.assertEqual(len(r), len(k) - 1)
            self.assertEqual(r, compare(k, [1] * 24, 12))
        # One possible loss may affect an arbitrary triple. Here the
        # edge projection would incorrectly allow three versions at cost two.
        self.assertEqual(compare([0, 1, 2, 3], [2, 1], 3), [1, 3, 5])

    def test_reversible_double(self):
        p = past(58, "choicesdebt")
        D = p["certificate"]
        self.assertEqual(len(D["paths"]), 55)
        self.assertEqual(len(D["solo"]), 37)
        single = dict(D["solo"])
        for x, y, i, d, e, v in p["joint"]:
            self.assertGreater(i, 0)
            self.assertLess(i, 130)
            self.assertGreaterEqual(v, 2)
            if y in single:
                self.assertEqual(d + e, single[x] + single[y])
            else:
                self.assertIsNone(e)

    def test_paid_suffix(self):
        from itertools import islice

        from composition.fiftyfive.stopaddress import games
        from composition.fiftysix._datescope import replay

        X = past(58, "choicesprefix")
        for (shape, rows), (sh, A, V, old) in zip(X, islice(games(), 2), strict=True):
            self.assertEqual(shape, sh)
            sensitive = set()
            heads = set()
            for g, (d, t, c, called, passed, win, n), T, check, m in rows:
                if win == 0 and m < 0:
                    sensitive.add((g, d))
                if not n:
                    self.assertFalse(check)
                    continue
                heads.add((g, d))
                self.assertEqual(passed, called)
                book = check[0]
                self.assertEqual(replay(V, A, T, book, 2)[0], g)
                # Compare probe indices before and after each permitted graft.
                for w, x, r in V:
                    a = b = 0
                    for _ in range(d):
                        q = old[a][0]
                        self.assertEqual(q, T[b][0])
                        if q < 0:
                            break
                        j = 1 + ((x >> q) & 1)
                        a, b = old[a][j], T[b][j]
            if sh[0] == 4:
                self.assertTrue({(16, 3), (17, 6), (18, 10)} <= sensitive)
                self.assertTrue({(17, 5), (18, 9)} <= heads)
            else:
                self.assertTrue({(16, 5), (17, 8)} <= sensitive)
                self.assertIn((17, 7), heads)

    def test_uniform_odd(self):
        from composition.fiftyeight.choicesoffset import compare

        row = past(58, "choicesoffset")["odd"]
        self.assertEqual(len(row["finite"]), 52)
        self.assertEqual(row["tail"], 107)
        for r in (3, 5, 7, 103, 105, 107, 10001):
            Q = 997 * r
            counts = [j * r // 2 for j in range(5)]
            x = compare(counts, [3 * f for f in row["margins"]], Q)
            # Distinct cells are necessary for the exhibited derivative minor.
            self.assertEqual([v // Q for v in x], [6, 7, 8, 9])
            self.assertTrue(all(v % Q for v in x))

    def test_puncture_transfers(self):
        from composition.fiftyseven.choicescalendars import color_masks, graphs

        count = []
        for P, p in zip(graphs(), past(58, "choicescover")["colors"], strict=True):
            count.append(sum(bool(row[2]) for row in p["proper"]))
            for v, (rest, k, three, order) in enumerate(p["proper"]):
                rows, r = color_masks(P, v)
                physical = set(rows.values())
                full = sum(r)
                if three:
                    self.assertTrue(
                        all(
                            any(x & (u | w) == u | w for x in physical)
                            for u, w in combinations(three, 2)
                        )
                    )
                    self.assertFalse(
                        any(x & sum(three) == sum(three) for x in physical)
                    )
                else:
                    for j in order:
                        self.assertTrue(full & j)
                        N = reduce(or_, [x & full for x in physical if x & j])
                        self.assertTrue(any(x & N == N for x in physical))
                        full ^= j
                    self.assertEqual(full, 0)
        self.assertEqual(count, [9, 8, 10])
