"""Independent checks on XLIX certificates. No external checkout required."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import product

from composition.campaign49 import ARCHIVE, PANELS, run
from composition.fortynine.common import old, past
from composition.fortynine.families import dictionary, family
from composition.fortynine.shapes import HOSTS, cuts, maps


def saved(k):
    return past(49, k)


def tensor(sh, terms):
    a, b, c = sh
    # Compare slices as independent bit vectors, including the off-diagonal cells.
    rows = [0] * (a * b * b * c)
    for x, y, z in terms:
        for i, j in product(range(a * b), range(b * c)):
            if x >> i & 1 and y >> j & 1:
                rows[i * b * c + j] ^= z
    return rows


def target(sh):
    a, b, c = sh
    return [
        int(j == h) << (k * a + i)
        for i, j, h, k in product(range(a), range(b), range(b), range(c))
    ]


class Campaign49(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for name in PANELS:
            self.assertTrue(saved(name), name)

    def test_full_multiplications(self):
        for sh, T in HOSTS.items():
            self.assertEqual(tensor(sh, T), target(sh))
        self.assertEqual(len(HOSTS), 20)
        self.assertEqual(
            sum(r["visits"] == [[1, a * b * c]] for (a, b, c), r in saved("shapes")), 6
        )

    def test_dictionary(self):
        for a, b, c in [(2, 2, 2), (2, 2, 3), (1, 3, 2)]:
            pools = [
                [x for x in range(1, 1 << n) if x.bit_count() <= 2]
                for n in (a * b, b * c, c * a)
            ]
            goals = [
                (i * b + j, j * c + k, k * a + i)
                for i, j, k in product(range(a), range(b), range(c))
            ]
            n = Counter(
                sum(all(x >> t & 1 for x, t in zip(box, g)) for g in goals)
                for box in product(*pools)
            )
            self.assertEqual(dictionary((a, b, c)), [n[i] for i in range(3)])
            self.assertEqual(max(n), 2)

    def test_arbitrary_labels_and_paired_cuts(self):
        labels = [Q(3, 5), Q(-1, 4), Q(5), Q(0)]
        value = Counter()
        for tag, x, y, z in family(labels):
            for i, j, k in product(x, y, z):
                value[i, j, k] += x[i] * y[j] * z[k]
        goal = {
            ((i, h), (j, h), (i, j)): 1
            for i, j, h in product(range(4), range(4), range(2))
        }
        self.assertEqual({k: v for k, v in value.items() if v}, goal)
        for n in range(2, 6):
            pairs = list(cuts(n))
            self.assertEqual(len(pairs), (2**n - 1) * 2 ** (n - 1))
            for x, y in pairs:
                A, B = maps(n, x, y)
                for i, u in enumerate(A + [y]):
                    for j, v in enumerate(B + [x]):
                        self.assertEqual((u & v).bit_count() % 2, int(i == j))

    def test_stacked_witnesses(self):
        from composition.fortynine.stacking import prices

        for items, T, blocks, (cost, end, counts) in saved("stacking"):
            self.assertEqual(tensor((4, 3, 4), T), target((4, 3, 4)))
            self.assertEqual(tensor((4, 2, 3), end), target((4, 2, 3)))
            self.assertEqual(prices((4, 3, 4), tuple(map(tuple, T)))[0], cost)
            self.assertEqual(cost, list(map(sum, zip(*blocks))))
            self.assertLess(cost[-1], min(cost[:2]))
        a = saved("obstructions")
        self.assertEqual(
            Counter((s[3], len(s[4])) for _, s in a), {(1, 4): 24, (1, 5): 2, (2, 4): 2}
        )
        self.assertEqual(sum(z for *_, h in saved("growth") for x, y, z in h), 9750)
        self.assertEqual(
            [
                r["statistics"]["different_lengths"]
                for sh, r in saved("shapes")
                if "examples" in r
            ],
            [21, 6, 1],
        )

    def test_pivot_and_isotropy(self):
        data = saved("coherence")
        self.assertEqual(data, json.loads(json.dumps(run("coherence", {}))))
        self.assertEqual(set(data["cycles"]), {"0", "1", "2"})
        for k, (_, _, shifts, classes) in data["cycles"].items():
            self.assertEqual(
                any(sum(s) % 4 == 0 for s in product(*shifts)), bool(int(k))
            )
            self.assertEqual(len(classes), int(k))

    def test_physical_openings(self):
        from composition.fortyeight.compiler import programs
        from composition.fortysix.compiler import model, physical

        G = {j: p for j, p, _ in programs()}
        hist = Counter()
        for j, floor, n, rows, baseline in saved("rises"):
            self.assertEqual((floor, sum(baseline)), (81, 17))
            self.assertEqual([t[0] for t in rows], [15, 16])
            hist[rows[0][1]] += 1
            for rise, value, actual, path in rows:
                _, m, _, users = model(G[j], 0)
                heights = []
                for i in path + [0]:
                    cnt = sum(not b & m and bool(u & (m | 1)) for b, u in users.items())
                    heights.append(sum(max(0, cnt - k) for k in (14, 15)))
                    if i:
                        m ^= 1 << i
                self.assertEqual(m, 0)
                self.assertEqual(sum(heights), value)
                self.assertEqual(
                    sum(max(0, x - y) for x, y in zip(heights, [0] + heights)), rise
                )
                self.assertEqual(actual, rise)
        self.assertEqual(hist, {83: 16, 86: 5, 88: 5})
        for fee in (83, 86, 88):
            j, t = next(
                (j, L[0][3]) for j, _, _, L, _ in saved("rises") if L[0][1] == fee
            )
            self.assertEqual(sum(physical(G[j], t, k)[1] for k in (14, 15)), 15)

    def test_policy(self):
        self.assertEqual(json.loads(json.dumps(run("policy", {}))), saved("policy"))
        for move, same, bits, paths in saved("policy"):
            self.assertTrue(same)
            self.assertIn(20, bits)
            self.assertNotEqual(set(paths[0][3]), set(paths[1][3]))
        for prog, rows in saved("eml"):
            for seed, v, counts, examples in rows:
                for prefix in ("blind", "observe"):
                    self.assertEqual(
                        sum(u for k, u in counts.items() if k.startswith(prefix)),
                        counts["common"],
                    )

    def test_analytic_and_geometric(self):
        z = saved("substitution")
        self.assertEqual(len(z["holes"]), 3)
        self.assertLess(z["common"]["shared"], sum(v["shared"] for v in z["separate"]))
        for z, p, data in saved("cubes")["pairs"]:
            self.assertEqual(data[0][:2], data[1][:2])
            for a, b, c, d in data:
                self.assertEqual(Q(a) * Q(b) - Q(c) ** 2, Q(d))
        from composition.fortyfive.pilots.verify import boundary, inside
        from composition.fortynine.geometry import bounds

        for (a, b), out, rows in saved("geometry"):
            self.assertEqual(
                [k for lo, hi, p in out if p[1] < 0 for k in range(lo, hi + 1)],
                list(range(84, 97)),
            )
            for n, h, w in rows:
                if Q(h) < 1:
                    u, v = w
                    T = [tuple((x, x) for x in boundary(Q(t, 10**8))) for t in u]
                    self.assertGreater(Q(v), 0)
                    self.assertEqual(
                        Q(v),
                        min(
                            inside(*T, p) for p in bounds((a, a + Q(h)), (n, n + Q(h)))
                        ),
                    )

    def test_metric(self):
        z = saved("metric")
        r = old("metric")
        v, w = z["spokes"], z["rates"]
        S = sum(v)
        for i, j, a, b in z["rim"]:
            self.assertAlmostEqual(a + v[i] * v[j] / S, -r["response"][i][j])
            self.assertAlmostEqual(
                b + (v[i] * w[j] + w[i] * v[j]) / S - v[i] * v[j] * sum(w) / S**2,
                -r["sensitivity"][i][j],
            )
        self.assertEqual(z["signed_changes"], 4)
        self.assertTrue(all(float(x) < 0 for x in z["minor"][1:-1].split(",")))

    def test_banks_and_envelope(self):
        z = saved("banks")
        self.assertEqual((z["n"], z["first"]), (66, None))
        self.assertTrue(all(any(v) for i, v, m in z["proof"]))
        self.assertTrue(all(0 < m < 1 << 66 for i, v, m in z["proof"]))
        E = saved("envelope")
        self.assertTrue(E["closed"])
        self.assertIsNone(E["proofs"][-1][3])
        self.assertEqual(E["choice"], E["proofs"][-1][0])
        self.assertGreater(Q(E["bound"]), Q(old("fox")["price"]))
        self.assertIn(E["choice"], saved("fox")["remaining"])

    def test_physical_priorities(self):
        for active, classes, rows, best, prices in saved("priority"):
            self.assertEqual(len(rows), 63)
            self.assertEqual(best[:2], [1, 201])
            self.assertEqual(best[-1], 382)
            self.assertTrue(all(sum(x[2][1:]) == 563 for x in prices))

    def test_equal_recurrence_different_price(self):
        rows, tests = saved("versions")
        self.assertTrue(all(x[2:] == [[[1, 2]], [[1, 2]]] for x in tests))
        dates, costs = rows[0][4:6]

        def optimal(surcharge):
            totals = [b + surcharge * (d == 1) for d, b in zip(dates, costs)]
            return [d for d, b in zip(dates, totals) if b == min(totals)]

        self.assertEqual(optimal(0), [1])
        self.assertEqual(optimal(182), [1, 5])
        self.assertEqual(optimal(183), [5])

    def test_fold_and_variation_certificates(self):
        variants = saved("fold")["feasible"]
        self.assertEqual(sum(r[3]["initial"] for r in variants), 22968)
        self.assertTrue(all(r[4] == 0 for r in variants))
        cuts = saved("banks")
        self.assertEqual(len(cuts["core"]), 36)
        self.assertEqual(len({t[-1] for t in cuts["proof"]}), 98)
        for group in saved("menus")["motion"]:
            for _, _, n, score, demands, sites in group:
                pairs = [t for t in demands if len(t) == 2]
                self.assertEqual((n, len(pairs), pairs[0]), (8, 2, pairs[1]))
                a, b = pairs[0]
                self.assertEqual((a ^ b).bit_count(), 1)
                self.assertTrue(
                    all(
                        max((x ^ a).bit_count(), (x ^ b).bit_count()) > 2
                        for x in sites
                        if x not in pairs[0]
                    )
                )

    def test_transfers(self):
        self.assertEqual(saved("knots")[0], {"0": 12, "6": 621, "7": 12, "8": 3})
        self.assertTrue(all(z[4] % z[5] == 0 for z in saved("knots")[1].values()))
        self.assertEqual(saved("recovery")[0][1], [False, False, True])
        self.assertEqual([v[1] for v in saved("pins")[-1]], [None, 19, 17])
        self.assertTrue(saved("exchange")["equal"])
        self.assertTrue(all(r[7] == r[8] for r in saved("exchange")["cache"]))
        self.assertEqual(saved("matrix")["tariffs"], [[[0, 5], 32256]])
        self.assertTrue(
            all(
                t[-1] == q[-2][0][1]
                for t, q in zip(saved("rotations"), old("rotations"), strict=True)
            )
        )
        self.assertEqual(len(saved("paths")), 6)
        self.assertEqual(sum(bool(t[-1]) for t in saved("rival")), 5)
        self.assertTrue(all(2 * c["packed"] == c["raw"] for a, b, c in saved("slopes")))
