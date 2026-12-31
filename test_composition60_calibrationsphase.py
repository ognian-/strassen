"""Independent receipts at the first dates and at both physical loss deadlines."""

import unittest
from collections import Counter
from functools import cache
from itertools import combinations

from composition.fiftyeight.calibrations_jointclock import onset10
from composition.fiftynine.cohort import mix
from composition.fiftyseven.calibrations_spares import TABLE, det
from composition.sixty.calibrationsclock import MESH, WIDTH, Q, evaluate, past, t, value


class Physical(unittest.TestCase):
    def test_lengths(self):
        rows = past(60, "calibrationsclock")["panels"]
        hit = onset10()
        for row, counts in zip(
            rows,
            [
                [2807, 2807, 1769, 651, 314],
                [2742, 2742, 1414, 451, 242],
                [2742, 2742, 1414, 451, 242],
            ],
            strict=True,
        ):
            self.assertEqual([x[0] for x in row["duration"]], counts)
            self.assertEqual(*row["duration"][:2])
            self.assertLess(row["length_changes"][0][1], row["count_changes"][0][0])
            self.assertLess(row["count_changes"][0][1], row["half"][0])
            for lo, hi, name in row["length_changes"] + row["count_changes"]:
                q = Q(name)
                c, b = evaluate(q)
                self.assertLessEqual(b[0], hit(q) * WIDTH)
                self.assertGreaterEqual(b[1], hit(q) * WIDTH)
                for i in [0, lo, hi, MESH]:
                    x, y = value(c, i)
                    a = t.onset(q, Q(i, MESH) * t.EPS) * WIDTH
                    self.assertLessEqual(x, a)
                    self.assertGreaterEqual(y, a)
            for x, y in zip(row["duration"][1:4], row["duration"][2:], strict=True):
                self.assertGreater(x[1], y[2])

    def test_rights(self):
        @cache
        def valid(alls):
            return all(det([a[i] for i in alls]) for a in TABLE["systems"])

        for kit, rights in zip(
            past(60, "calibrationskits"), past(60, "calibrationsrights"), strict=True
        ):
            names = kit["start"]
            self.assertEqual(names, rights["start"])
            self.assertEqual([p for p, _ in rights["lost"]], [[4, 7], [4, 7]])
            self.assertEqual(sum(m for _, m in rights["use"]), 90)
            self.assertEqual(
                kit["hist"], [[22, 15, 9, 9, 9, 84], [29, 15, 15, 9, 9, 48]]
            )
            self.assertEqual([r[1] for r in kit["winners"]], [22, 15, 9, 9, 9])
            for r, cap, K, rows in [
                *kit["winners"],
                [1, 22, [i for i, _ in rights["use"]], rights["receipt"]],
            ]:
                self.assertEqual(len(rows), 37)
                self.assertEqual(
                    sorted(tuple(pair) for _, pairs, _ in rows for pair in pairs),
                    list(combinations(range(11), 2)),
                )
                for t0, pairs, install in rows:
                    self.assertTrue(set(install) <= set(K) and install)
                    self.assertTrue(all(set(pair) <= set(t0) for pair in pairs))
                    V = [j for j in range(11) if j not in t0]
                    self.assertTrue(valid(tuple(sorted(names[j] for j in V))))
                    full = len(pairs) > 1 or [5, 7] in pairs
                    self.assertLessEqual(
                        1 + (8 if full else 7) * ((len(install) + r - 1) // r), cap
                    )
                    for x in V:
                        if not full and x in (5, 7):
                            z = next(i for i in t0 if i in (5, 7))
                            adds = [names[z]]
                        else:
                            adds = install
                        for z in adds:
                            self.assertTrue(
                                valid(
                                    tuple(sorted([names[j] for j in V if j != x] + [z]))
                                )
                            )
        valid.cache_clear()

    def test_population(self):
        def power(E):
            U = [((0, 0, 0),)]
            for _ in range(13):
                U.append(mix(U[-1], tuple(map(tuple, E))))
            return U

        cases = past(60, "calibrationsphase")["cases"]
        self.assertEqual(
            sorted(i for row in cases for i in row["ids"]), list(range(936))
        )
        counts = Counter()
        hidden = Counter()
        for row in cases:
            a, b, w, _, options = row["total"]
            hidden[w] += len(row["ids"])
            self.assertEqual(w, min(max(x - a, y - b) for x, y in options))
            if row["kind"] != "later":
                counts[row["kind"]] += len(row["ids"])
                continue
            u, q, v, s, h, *rest = row["special"]
            counts[h] += len(row["ids"])
            E, D, V = map(power, rest[-3:])
            for k in (h - 1, h):
                blind = 20 * k
                for j in (0, k - 1, k):
                    W = (*mix(E[k - j], D[j]), *V[k])
                    for d in range(1, k + 1):
                        actual = min(c for x, y, c in W if max(x, y) <= blind - d)
                        want = u * k + q * d
                        if d <= k - j:
                            want = min(want, v * k + s * d)
                        self.assertEqual(actual, want)
                self.assertEqual((u * k + q > v * k + s), k == h)
        self.assertEqual(counts, {"stable": 830, "now": 94, 5: 4, 8: 2, 13: 6})
        self.assertEqual((hidden[0], max(hidden)), (899, 26))
        mix.cache_clear()
