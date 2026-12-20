"""Independent recomputations from the eight XXVII digit-group certificates."""

import unittest
from collections import Counter
from functools import lru_cache
from itertools import combinations
from zlib import decompress

from composition.campaign27 import ARCHIVE
from composition.twentyfive.harmonics import shadows
from composition.twentyseven import digits, exchange, faces, incidence, rdic, union
from composition.twentyseven.common import XXV, get


def read(key):
    return get(key, ARCHIVE)


class DigitTests(unittest.TestCase):
    def test_face_two_witnesses(self):
        z = read("faces")
        self.assertEqual(len(z["triples"]), 655)
        self.assertEqual(z["checked"], [1781, 1381])
        for k, b in zip(
            ("eight", "sixteen", "joint"),
            ([16, 18, 26, 34, 16, 16], [30, 30, 56, 58, 30, 30], [0, 1, 0, 0, 0, 1]),
        ):
            self.assertEqual([x["bound"] for x in z[k]["global_bounds"]], b)
            self.assertEqual([x["bound"] for x in z[k]["extended"]], b[::2][:2])
        self.assertEqual(max(t[4] for t in z["eight"]["records"]), 14)
        prior = {(i, j): p for i, j, _, p, q in get("faces", XXV)["answers"]}
        shared = (108, 161)
        matrix = []
        for t, ys, lifts in z["triples"]:
            if t[1:] != [108, 161] or t[0] not in (59, 80):
                continue
            (y,) = ys

            def price(p, k):
                hit = next(i for i, v in enumerate(t) if v not in p)
                # Re-embed the old chart by inserting a zero at hit.
                a = prior[p][k]
                cut = 1 << (25 + hit)
                inside = (a & (cut - 1)) | ((a & -cut) << 1)
                fee = (inside ^ (y & ~cut)).bit_count()
                self.assertEqual(fee, faces.revision((a,), (y,), hit)[0])
                return fee

            fixed = max(
                min(price(p, k) for k in range(len(prior[p])))
                for p in combinations(t, 2)
                if p != shared
            )
            matrix.append([max(fixed, price(shared, k)) for k in range(len(prior[shared]))])
        self.assertEqual(matrix, [[16, 10, 10, 8], [6, 16, 16, 16]])
        self.assertEqual(
            [x[0] for x, v in zip(z["triples"], z["joint"]["records"]) if v[-1]], [[13, 28, 161]]
        )

    def test_digits(self):
        z = read("digits")
        self.assertEqual(z["verification"], [197, 197])
        self.assertEqual([v[-1] for v in z["differences"]], [181, 63998])
        for j, ((_, edges, ans), (_, shared, sol)) in enumerate(z["whole"]):
            self.assertEqual(edges, shared)
            self.assertTrue(all(not (a & b) for a, b in combinations(edges, 2)))
            self.assertEqual(len(edges), [14, 15, 17, 13, 17][j])
            self.assertEqual(ans, (list(digits.hit(tuple(edges)))))
            self.assertEqual(ans[0], len(edges))
            self.assertEqual(ans, sol)
        self.assertEqual([v for v in z["whole"][2][0][1] if v.bit_count() > 1], [12])
        for j, stream in enumerate(z["streams"]):
            v = iter(map(int, decompress(bytes.fromhex(stream)).split()))
            rows = list(zip(v, v, v, v))[170:]
            self.assertEqual(len(rows), 14110)
            tab = z["classes"]
            self.assertEqual(
                sum(tab[i][1][0] > tab[k][1][0] for i, k, a, b in rows), [0, 0, 14, 0, 14][j]
            )
            self.assertEqual(sum(a > 0 for i, k, a, b in rows), [428, 319, 527, 0, 527][j])
        # Every pair can share a repair while no single repair covers
        # the full fibre. Choice readings must test the triple too.
        f, c, h, m = digits.conflicts({(1, 2), (1, 4), (2, 4)})
        self.assertEqual((c, h, m), ({3}, 1, 1))

    def test_conditional_incidence(self):
        z = read("incidence")
        self.assertEqual([z[k]["all"]["count"] for k in ("incidence", "digits")], [7302, 156])
        records = get("incidence")["incidence"]["records"]
        marks = Counter()
        charged = Counter()
        for v, r in zip(z["incidence"]["records"], records, strict=True):
            if not v[0] or v[1]:
                continue
            self.assertEqual(v[2:5], [2, 2, 2])
            self.assertEqual(v[8:12], [1, 1, 1, 0])
            split = v[12]
            self.assertIn(split, incidence.ORDER)
            marks[split] += 1
            menus = [set(b) for a, b in r[5]]
            self.assertFalse(set.intersection(*menus))
            for group in (split, 63 ^ split):
                (q,) = set.intersection(*(m for i, m in enumerate(menus) if group >> i & 1))
                self.assertEqual(q.bit_count(), 1)
            for x in v[-1]:
                charged[x[-1]] += 1
                self.assertEqual(x[1:8], [min((a & ~x[0]).bit_count() for a in m) for m in r[2]])
        self.assertEqual(marks, {19: 3428, 7: 6})
        self.assertEqual(charged, {1: 6868, 2: 6})

    def test_reset(self):
        z = read("rdic")
        self.assertEqual(z["supports"], [113, 96, 258])
        v = z["panels"]
        self.assertEqual([len(v["1_" + str(j)]["missed"]) for j in range(4)], [22, 2, 180, 59])
        joint = v["combined"]["all"]
        self.assertEqual(
            [joint[k] for k in ("observations", "both", "split", "states")],
            [43218, 16180, 235, 43453],
        )
        self.assertEqual(v["combined"]["optimal"]["both"], 0)
        self.assertEqual(v["combined"]["rooted"]["observations"], 594)
        details = v["combined"]["physical"]
        self.assertEqual(
            [details[k] for k in ("observations", "both", "split", "states")],
            [52724, 18935, 240, 52964],
        )
        self.assertEqual(v["combined"]["physical_optimal"]["split"], 0)
        p = get("rdic", XXV)
        pred = rdic.old.masks(p["keys"])
        key, a, b, f0, f1, x0, x1 = joint["required"][0]
        self.assertEqual([a, b, f0, f1], [24, 20, 24, 15])
        # Reverse search from both histories to the original physical
        # addresses. Recover each independently from the archived menus.
        menus = [decompress(bytes.fromhex(x)) for r in p["results"] for x in r["allowed"]]
        for r, (tri, fee, *path) in enumerate(joint["examples"][0]):
            all_ = set(range(47)) - set(rdic.TRIPLES[tri])
            here = sum(1 << j for j in all_)
            for x, yes, charge in path:
                self.assertEqual(charge, rdic.fee(x, pred))
                self.assertTrue(any(x == here & t for q in pred for t in (q, ~q)))
                here = x if yes else here ^ x
                fee -= charge
            self.assertEqual((here, fee), (key[0], [a, b][r]))
            self.assertEqual(sum(y for x, y, c in path), 1 - r)
            self.assertTrue(
                any(
                    [
                        sum(
                            1 << j
                            for j, z in zip(sorted(all_), m[44 * tri : 44 * tri + 44])
                            if z >> d & 1
                        )
                        & here
                        for d in range(3)
                    ]
                    == key[1:]
                    for m in menus
                )
            )

        @lru_cache(None)
        def price(s, r):
            if any(not s & ~x for x in key[1:]):
                return 0
            if r < 0:
                return 10000
            return min(
                [10000]
                + [
                    rdic.fee(x, pred) + max(price(x, r - 1), price(s ^ x, r))
                    for p in pred
                    for x in (s & p, s & ~p)
                    if x and x != s
                ]
            )

        self.assertEqual([price(key[0], i) for i in (0, 1)], [f0, f1])
        # A second collision survives retaining the full physical triple.
        original = (1 << 47) - 1 - sum(1 << j for j in (4, 8, 16))
        groups = [
            sum(
                1 << j
                for j, m in zip(union.positions(original), menus[0][44 * 4001 : 44 * 4002])
                if m >> a & 1
            )
            for a in range(3)
        ]
        for path in ([(93826468566085, 1)], [(131072, 0), (46911019592362, 0)]):
            mask = original
            fee = 65
            for x, yes in path:
                self.assertTrue(any(x == mask & p for b_ in pred for p in (b_, ~b_)))
                fee -= rdic.fee(x, pred)
                mask = x if yes else mask ^ x
            self.assertEqual([mask, *[x & mask for x in groups]], key)
            self.assertEqual(fee, 24 if len(path) == 1 else 20)
        self.assertTrue(all(x <= u and y <= v < x for _, u, v, x, y, *_ in joint["required"]))

    def test_union(self):
        z = read("union")
        self.assertEqual(z["bounds"], [135124, 153115])
        self.assertEqual(z["old"], [134560, 153643])
        for row, prior in zip(z["rows"], get("union")["rows"], strict=True):
            self.assertLessEqual(prior["lower"], row["lower"])
            self.assertLessEqual(row["lower"], row["upper"])
            self.assertLessEqual(row["upper"], prior["upper"])
            roots = [y for _, _, *v in row["disjoint"] for y in v]
            self.assertEqual(len(set(roots)), len(roots))
        t = z["rows"][8]
        self.assertEqual([t["lower"], t["upper"], z["rows"][2]["upper"]], [2032, 2032, 17216])
        self.assertEqual(
            t["cells"]["separated"], (56 * 2 * 11 + 16) ** 2 // 2 - (56 * 11**2 + 8**2)
        )
        graph = t["cells"]["graph"]
        self.assertIsNone(union.residual(graph, 7)["answer"])
        sets = t["cells"]["residual"][1]["answer"]
        self.assertEqual(len(sets), 8)
        labels = (0, 1, 4, 8, 5, 9, 12, 13)
        for mask in sets:
            self.assertTrue(all(not graph[i] & mask for i in union.positions(mask)))
            for d in (-1, 0, 1, 4, 8):
                needed = 0
                for i in union.positions(mask):
                    k = (
                        2 * labels.index(labels[i // 2] | d) + (i & 1)
                        if d > 0
                        else 2 * (i // 2) - d
                    )
                    needed |= 1 << k
                self.assertTrue(any(not needed & ~s for s in sets))
        overlay = t["overlay"]
        self.assertEqual(len(overlay["moves"]), 336 * 3)
        self.assertTrue(
            all(i == 9 and k == 0 for i, k in zip(overlay["moves"][1::3], overlay["moves"][2::3]))
        )

    def test_paths(self):
        z = read("paths")
        for r in z["records"]:
            j = (2, 4, 5).index(r["n"])
            self.assertEqual(len(r["itineraries"]), [2, 14, 84][j])
            for i, out in enumerate(r["answers"]):
                v = out["choices"]
                self.assertEqual(dict(v["pair"]["valid"])[6], 320)
                self.assertEqual(v["none"]["minima"][2], [220, 423, 497][j])
                self.assertEqual(v["mixed"]["minima"][0], [None, 88, None][j])
                self.assertEqual(v["mixed_old"]["minima"][0], [None, 40, 89][j])
                self.assertEqual(
                    v["pair"]["minima"][0], [6 if i ^ bool(r["root"]) else 10, 6, 10][j]
                )
            self.assertGreater(r["return_floor"], 10)
        self.assertEqual(sum(x[1] for x in z["fronts"]), 7266)

    def test_exchange(self):
        z = read("exchange")
        self.assertEqual([v[0] for v in z["summary"][0][2]], [74, 230, 74])
        self.assertEqual(z["summary"][0][2][1][2][1][0], 6)
        for side in range(2):
            rec = next(t for t in z["trips"] if t[:4] == [side, 5, 1, 0])
            for i, ref in enumerate(rec[-1]):
                options, results = z["loops"][ref]
                d, states, count, physical, path, rank = results[1]["first"][1]
                self.assertEqual(d, 140 if i else (40, 50)[side])
                self.assertEqual(count, 2940 if i else (2, 8)[side])
                w = tuple(x for j in path for x in options[j][0])
                self.assertEqual(len(w), d)
                self.assertEqual(list(exchange.reading("late1", w)), rank)
                self.assertNotEqual(sum(rank[:9]), sum(rank[9:]))

    def test_harmonics(self):
        z = read("harmonics")
        self.assertEqual(z["alias"], [0, 0])
        six = z["six"]["spectra"]
        self.assertEqual(len(z["six"]["short"]), 49)
        self.assertEqual([six[0]["live"], six[0]["undo"][0][0]], [65, 461])
        self.assertEqual(Counter(six[0]["known"][0]), {65: 42, 81: 15, 96: 6})
        lo6, hi6 = shadows(6)
        arc = get("harmonics")["wire"]
        good = set(arc["groups"][83])
        initial = six[83]["hidden"][-1]
        self.assertEqual(initial, 4295033119)
        answers = []
        for cmd in (5, 3):
            current = initial & ~hi6[cmd]
            self.assertIn(current, good)
            opts = [
                ((face & ~current).bit_count(), j)
                for j, face in enumerate(lo6)
                if current | face not in good
            ]
            answers.append([min(opts)[0], {j for d, j in opts if d == min(opts)[0]}])
        self.assertEqual(answers[0], [1, {40, 48}])
        self.assertEqual(answers[1][0], 4)
        self.assertTrue(answers[0][1].isdisjoint(answers[1][1]))
        self.assertEqual(sum(six[v[0]]["hidden"][3] for v in arc["rows"]), 18530)
        self.assertTrue(all(max(r["known"][i]) <= r["undo"][i][0] for i in range(4) for r in six))
        w = z["seven"]
        self.assertEqual(sum(len(w["groups"][j]) for j in w["rows"]), 625659)
        self.assertEqual(len(w["groups"]), 1120)
        self.assertTrue(all(y[1] == 1 for s in w["spectra"] for y in s["measure"]))
        k, x, y, p, q = w["example"]
        lo = shadows(7)[0]
        g = set(w["groups"][k])
        self.assertTrue(all((x | u in g) == (y | u in g) for u in g))
        for m, ans in ((x, p), (y, q)):
            rates = [((u & ~m).bit_count(), i) for i, u in enumerate(lo) if m | u not in g]
            self.assertEqual([j for b, j in rates if b == min(rates)[0]], ans)
        self.assertTrue(set(p) & set(q))
        self.assertNotEqual(p, q)


if __name__ == "__main__":
    unittest.main()
