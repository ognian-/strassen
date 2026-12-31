"""Independent finite optimizations on the two physical calendars."""

import json
import unittest
from itertools import combinations, product

from composition.campaign59 import ARCHIVE


def read(key):
    return json.loads((ARCHIVE / (key + ".json")).read_text())


def minimize(h, T, data):
    caps = {(0, 0, 0)}
    bills = {}
    for k in range(2 * h + 1):
        for take in combinations(range(T), k):
            if not all(sum(data[t][2][i] for t in take) >= h for i in range(6)):
                continue
            u, q, e = (
                sum(t not in take and data[t][1] == kind for t in range(T))
                for kind in "UQA"
            )
            caps.add((u, q, e))
        for u, q, e in caps:
            if u + q + e < h:
                continue
            for i, j, c, d in product(range(h + 1), repeat=4):
                if c > q or j > u:
                    continue
                even = max(0, i + j - u, i + j + c + d - u - q)
                if even > min(i, e):
                    continue
                for sib, g in zip(("point", "action", "both"), (3, 4, 7), strict=True):
                    if not all(
                        sum(
                            n
                            for n, bit in zip((i, j, c, d), (1, 2, 3, 7), strict=True)
                            if (bit & v).bit_count() % 2
                        )
                        >= h
                        for v in range(1, 8)
                        if v & g
                    ):
                        continue
                    odd = 2 * i + 3 * j + 4 * (c + d) + 2 * even
                    evenval = 4 * (i + j) + 5 * (c + d) + even
                    b = bills.setdefault((k, sib), [10**8] * 2)
                    b[:] = min(b[0], odd), min(b[1], evenval)
    return bills


class TestTwoClocks(unittest.TestCase):
    def test_horizon(self):
        D = read("together")
        for h, R in D["schedules"][:2]:
            bills = minimize(h, 6 * h - 3, D["dates"])
            for k, goal, _counts, fees, _distance, _word in R:
                self.assertEqual(fees[:2], bills[k, goal])
            self.assertTrue(all(k >= (4 * h + 2) // 3 for k, g in bills))
            self.assertEqual(len([v for v in bills.values() if v[0] <= 0]), 0)

    def test_receipts(self):
        D = read("together")
        for h, R in D["schedules"]:
            for k, goal, counts, fees, distance, items in R:
                if not items:
                    continue
                self.assertEqual(len(items), len({j[0] for j in items}))
                self.assertLessEqual(max(j[0] for j in items), 6 * h - 3)
                K = [a[0] for a in items if a[1] == "K"]
                P = [a for a in items if a[1] != "K"]
                self.assertEqual(len(K), k)
                self.assertEqual(
                    [sum(D["dates"][(j - 1) % 60][2][i] for j in K) for i in range(6)],
                    distance,
                )
                self.assertGreaterEqual(min(distance), h)
                for t, n, r, f in P:
                    self.assertIn([r, f, n], D["dates"][(t - 1) % 60][3])
                self.assertEqual(sum(f for t, n, r, f in P), fees[0])
                self.assertEqual(
                    counts[:4], [sum(r == b for t, n, r, f in P) for b in (1, 2, 3, 7)]
                )
                g = {"point": 3, "action": 4, "both": 7}[goal]
                for i, j in combinations(range(8), 2):
                    if (i ^ j) & g:
                        self.assertGreaterEqual(
                            sum(((i ^ j) & r).bit_count() % 2 for t, n, r, f in P), h
                        )

    def test_clients(self):
        for k, alpha, p, b, w in read("clienttime"):
            self.assertGreater(min(b), min(p))
            self.assertGreater(min(p), alpha)
            if w:
                self.assertEqual(
                    len(
                        {tuple(j for j, r in enumerate(a) if r < 0) for a in w.values()}
                    ),
                    1,
                )
                for i, j, t in [
                    ("point", "action", alpha),
                    ("point", "both", alpha),
                    ("point", "bothPB", min(p)),
                    ("action", "both", min(b)),
                ]:
                    self.assertEqual(w[i][: t - 1], w[j][: t - 1])
                    self.assertNotEqual(w[i][t - 1], w[j][t - 1])
                self.assertTrue(all(len(v) == 18 * k - 3 for v in w.values()))

    def test_origins(self):
        from composition.fiftyeight.lastbit import named

        X, Y = map(named, (21, 22))
        D = read("together")["dates"]
        for i, s in enumerate((0, 15, 1, 2)):
            self.assertEqual(
                [int(a != b) for a, b in zip(X[s], Y[s], strict=True)],
                [r[2][i] for r in D[:30]],
            )
        for j in range(31):
            v = [0] * 6
            for t in range(120):
                if t % 30 + 1 != j:
                    v = [a + b for a, b in zip(v, D[t % 60][2], strict=True)]
                self.assertEqual(min(v), min(v[:4]))

    def test_extension(self):
        D = read("together")["dates"]
        for a in read("lateknots"):

            def reads(j, missing=a["missing"]):
                return [0] * 6 if 1 + (j - 1) % 30 == missing else D[(j - 1) % 60][2]

            rows = a["rows"]
            self.assertEqual(
                sorted(x for c in a["chains"] for x in c), list(range(len(rows)))
            )
            for i, j in combinations(a["antichain"], 2):
                self.assertTrue(
                    any(x > y for x, y in zip(rows[i], rows[j], strict=True))
                )
            for path, skips in zip(a["chains"], a["skip"], strict=True):
                for i in path:
                    h, t, u, v, *_ = rows[i]
                    self.assertEqual(sum(w <= t for w in skips), u + v)
                    for k in range(6):
                        self.assertGreaterEqual(
                            sum(reads(j)[k] for j in range(1, t + 1) if j not in skips),
                            h,
                        )
            self.assertEqual(len(a["chains"]) == 4, a["missing"] in (20, 22, 26, 28))
