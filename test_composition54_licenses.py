"""Physical paths, color counts and exact state distinctions."""

from collections import Counter
from itertools import pairwise, permutations
from unittest import TestCase

from composition.fiftyfour._billmachine import direct
from composition.fiftyfour._licenses import FIRST, OFFERS, N, classes, panel
from composition.fiftyfour.billstates import formula
from composition.fiftyfour.common import past
from composition.fiftyfour.jointlists import counts, inverse


class DirectedReturns(TestCase):
    def test_scan(self):
        Z = past(54, "secondreturns")
        W = past(54, "chainroles")
        for i, v in enumerate(Z):
            self.assertEqual(
                sum(a["arcs"] for _, a in v["by_orders"]), [9487, 21319][i]
            )
            self.assertEqual(len(v["parallel"]), [32, 234][i])
            self.assertEqual(len(v["complement"]), [105, 38][i])
            self.assertTrue(all(not t[4] and not t[5] for t in v["parallel"]))
            self.assertTrue(all(t[3] == t[4] for t in v["complement"]))
            self.assertEqual(max(t[3] for t in v["parallel"]), [201, 34][i])
            self.assertEqual(len(W["physical"][i]["both_sides"]), [2, 0][i])
        self.assertEqual(W["control"][1], [[4, 5], [4, 4], [4, 4], [3, 4]])

    def test_paths(self):
        results = past(54, "doublepay")
        seen = set()
        for (
            i,
            name,
            index,
            receipts,
            repeat,
            fees,
            z,
            bills,
            one,
            scores,
            *p,
        ) in results["runs"]:
            self.assertEqual(
                min(bills), min(t for v in scores for t in v if t is not None)
            )
            if index != 1:
                continue
            R = panel(i)
            tick, u, v, alpha, beta, h = fees
            A, B = FIRST, OFFERS[i][name]
            (path,) = p
            a, b = 0, 0
            self.assertEqual(tuple(path[: len(R.prefix)]), R.prefix)
            self.assertEqual(
                tuple(path[len(R.prefix) - 1 : len(R.prefix) + 1]), A[::-1]
            )
            self.assertGreaterEqual(path[-1], N)
            self.assertLess(max(path[:-1]), N)
            for x, y in pairwise(path[len(R.prefix) :]):
                if (x, y) == A:
                    a += 1
                elif (x, y) == B:
                    b += 1
                else:
                    self.assertTrue(R.edges[x, y])
            hit = iter(path[len(R.prefix) :])
            self.assertTrue(all(x in hit for x in receipts))
            bill = (
                (len(path) - 1) * tick
                + u * (a > 0)
                + v * (b > 0)
                + alpha * a
                + beta * b
                + h * (1 + int(2 in R.kind[path]))
            )
            self.assertEqual(bill, min(bills))
            if fees[0] == 4:
                self.assertLess(bills[3], min(bills[:3]))
                seen.add((i, name))
        self.assertEqual(len(seen), 8)

    def test_list_inversion(self):
        for i, S in enumerate(past(54, "jointlists")):
            R = panel(i)
            for name in ("parallel", "apart"):
                U = OFFERS[i][name]
                z = next(row for row in S if list(U) in row["offers"])
                moments = {tuple(t[:4]): t[-1] for t in z["moments"]}
                V = classes(R, U)
                C = Counter()
                y = FIRST[0]
                for a, b in permutations([j for j in range(N) if j != y], 2):
                    pair = (int(V[y, a]), int(V[a, b]))
                    C[tuple(pair.count(i) for i in (1, 2, 3))] += 1
                self.assertEqual(counts(inverse(moments), 2), C)
                self.assertEqual(z["private"], max(min(a, b) for p, a, b, c in moments))
                self.assertEqual(z["total"], max(a + b + c for p, a, b, c in moments))

    def test_reports(self):
        for i, rec in enumerate(past(54, "tollgap")):
            R = panel(i)
            for name in ("parallel", "apart", "series"):
                Z = classes(R, OFFERS[i][name])
                calc, _data, extra, hub = formula(Z, R.kind)
                self.assertFalse(Z[hub].any() or Z[:, hub].any())
                r, s = 2, 3
                out = direct(Z, R.kind, (1, r - 1, s - 1, 0, 0))
                self.assertEqual(
                    [x[-1] for x in out], [calc(r, s, 1)[0], calc(r, s, 1)[0] + extra]
                )
            self.assertEqual(rec["curve"], [[48, 71], [32, 48]][i])
            for n, m, total, inventory in rec["counts"]:
                self.assertEqual(m, 6 * n + 11)
                a, b = rec["curve"]
                self.assertEqual(total, a * n + b)
                self.assertGreater(inventory, total)
        for i, p in enumerate(past(54, "exitlayers")):
            self.assertEqual(
                p["counts"][0]["linear"], [[2, 314, 64], [2, 372, -279]][i]
            )
            self.assertEqual(p["counts"][1]["linear"], [[1, 417, 428], [1, 496, 99]][i])
            self.assertEqual(p["between"][-1], [3393, 3574][i])
