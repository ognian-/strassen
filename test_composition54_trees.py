from collections import Counter
from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfour import _trees as tr
from composition.fiftyfour import centroid, compatible, founders, spr
from composition.fiftyfour._project import masks, project
from composition.fiftyfour.common import past


class TreeChart(TestCase):
    def test_names(self):
        c = past(54, "centroid")[0]
        self.assertEqual(c["key"], "barrier")
        floor = Counter()
        cost = Counter()
        for i in range(tr.volume(6)):
            t = tr.unrank(6, i)
            v = tr.score(t, c["words"])
            self.assertEqual(tr.rank(t), i)
            floor[sum(1 << j for j, x in enumerate(v) if x > 1)] += 1
            cost[sum(v)] += 1
        self.assertEqual(floor, dict(c["floors"]["by_mask"]))
        self.assertEqual((min(cost), cost[min(cost)]), (8, 1))
        self.assertEqual(
            tr.name(tr.unrank(6, c["support"]["ranks"][0])), "63,62,60,56,24"
        )

    def test_floor(self):
        for v in [[], [5, 7], [3, 12], [3, 5], [1, 1, 7, 0, 15]]:
            g = compatible.hierarchy(4, v)
            names = [tr.unrank(4, i) for i in range(tr.volume(4))]
            valid = {t for t in names if set(v) - {0} <= {u[0] for u in tr.nodes(t)}}
            self.assertEqual(
                {compatible.unpack(4, g, i) for i in range(compatible.count(g))}, valid
            )
            self.assertEqual(
                {compatible.rank(g, t) for t in valid}, set(range(len(valid)))
            )
        for v in past(54, "centroid"):
            f = v["floors"]
            self.assertEqual(
                centroid.audit(
                    len(v["words"][0]), dict(f["by_mask"]), v["stats"]["volume"]
                )["signed"],
                f["signed"],
            )

    def test_projection(self):
        v = [a + 16 * b for a, b in product([1, 2, 3], repeat=2)]
        for r in range(1, len(v) + 1):
            for right in combinations(v, r):
                c, q = masks(17, [(i, None) for i in right])
                for p in v:
                    shift, x = project(p, 17, c, q)
                    for y in right:
                        d = p & y
                        self.assertEqual(
                            shift + (x & (51 ^ y)).bit_count(),
                            int(not d & 3) + int(not d & 48),
                        )

    def test_shadows(self):
        C = past(54, "centroid")[2:]
        G = past(54, "filtering")["cases"][2:]
        self.assertEqual(sum(v["stats"]["narrow_losses"] for v in C), 117408)
        self.assertEqual(sum(v["fees"]["projected_writes"] for v in C), 25235284)
        for v, d in zip(C, G, strict=True):
            arms = d["methods"]
            for x in arms.values():
                for (ok, spent), q in zip(x["limits"], d["quotas"], strict=True):
                    self.assertLessEqual(spent, q)
                    self.assertEqual(ok, x["bill"]["total"] <= q)
            filt = arms["filter"]
            self.assertEqual(filt["bill"]["count"], len(v["support"]["ranks"]))
            self.assertGreater(
                arms["PROJECT"]["bill"]["total"], arms["BLOCKS"]["bill"]["total"]
            )
            self.assertLess(filt["bill"]["total"], arms["BLOCKS"]["bill"]["total"])

    def test_blind(self):
        for v in past(54, "refunds")[2:]:
            b = v["blind_refund"]
            self.assertEqual(b["paid"], 64 + b["saved"] // 10)
            self.assertTrue(
                all(y[1] > z[1] for y, z in zip(b["changes"], b["changes"][1:]))
            )
            for k, _, _, last in v["trials"]:
                self.assertEqual(last[0], k + v["fee"] // 10)

    def test_edits(self):
        r = past(54, "spr")
        self.assertEqual(r["universe"], sum(c["new"] for c in r["cases"]))
        for i in (3, 4):
            c = r["cases"][i]
            a, (cut, w), b, word = c["sample"]["failure"]
            h = next(
                z
                for (x, y), z in spr.branch(spr.FOREST[a], i == 3)
                if (x, y) == (cut, w)
            )
            self.assertFalse(any(cut & v and (cut & v) not in (cut, v) for v in h))
            p = r["bank"][:]
            self.assertEqual(word, spr.direct(h, p) ^ spr.direct(spr.FOREST[b], p))
            self.assertEqual(word.bit_count(), 2)
            p[29] = r["probes"][1]
            self.assertGreaterEqual(
                (spr.direct(h, p) ^ spr.direct(spr.FOREST[b], p)).bit_count(), 3
            )

    def test_partition(self):
        # Exhaust arbitrary assignments to both anonymous bins.
        prices = [13, 14, 16, 19, 21]
        gross = max(
            sum(
                sum(
                    max(
                        0,
                        sum(
                            2 * q - v for v, i in zip(prices, z, strict=True) if i == b
                        ),
                    )
                    for q in founders.REWARDS
                )
                for b in (0, 1)
            )
            for z in product([0, 1], repeat=len(prices))
        )
        self.assertEqual(founders.bands(prices)[1][1], gross)

    def test_native(self):
        z = past(54, "founders")
        self.assertEqual((z["keys"], z["seeds"]), (1200, 400))
        for cohort in z["cohorts"]:
            c = cohort["panels"]["all"]
            costs = [v for v, k in c["costs"] for _ in range(k)]
            for r, h, buy, base, best, one, two, first, last, oracle in c["prices"]:
                raw = [2 * r - v for v in costs]
                self.assertEqual(sum(raw), buy)
                self.assertEqual(0 if r < 10 else buy, base)
                self.assertEqual(max(0, buy), best)
                self.assertEqual(sum(max(0, v) for v in raw), oracle)
                self.assertEqual(
                    sum(2 * r - v for v in costs if v - 3 <= h) - len(costs), one
                )
                self.assertEqual(first, last)
                self.assertEqual(one - first, two)
        self.assertEqual([x[1] for x in c["best"]], [449, 463, 464, 464])
