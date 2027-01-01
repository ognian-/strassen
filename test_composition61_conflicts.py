"""LXI. Deletion prices on roster restrictions, labelled histories and boundary flags."""

import unittest
from itertools import combinations as choose
from math import comb

from composition.fiftyseven.choicesbase import past
from composition.sixty.lagsections import states, union


class ConflictTests(unittest.TestCase):
    def test_jones(self):
        D = past(61, "conflicts")
        self.assertEqual(
            [sum(row[3] for row in D["complete"][j]) for j in ("4", "3")], [686, 54]
        )
        self.assertEqual([D["complete"][j][-1][3] for j in ("4", "3")], [612, 39])
        for key, p, bill in (
            ("five", 4, 3),
            ("eight", 4, 5),
            ("four", 3, 1),
            ("six", 3, 2),
        ):
            T = D[key]
            self.assertEqual(T["counts"][-1], {str(bill): 1})
            for s, k in zip(states(p), T["refusal_by_state"], strict=True):
                self.assertEqual(
                    [not union(s, u) for u in T["roles"]],
                    [bool(k >> j & 1) for j in range(len(T["roles"]))],
                )
        self.assertEqual(
            [len(D["previous"]["whole" + j][0]) for j in ("4", "3")], [21, 8]
        )

    def test_prices(self):
        obj = past(61, "conflicts")["physical"]
        for key in ("lag", "seven", "overlap_jones", "overlap_shelves"):
            q = obj[key]
            for i, (p, c) in enumerate(q["prices"]):
                r = [(i & t).bit_count() for t in q["refuse"]]
                self.assertEqual(min(r), p)
                self.assertEqual(
                    [j for j, z in enumerate(r) if z == p],
                    [j for j in range(len(r)) if c >> j & 1],
                )
        self.assertEqual(obj["overlap_jones"]["need"], obj["overlap_shelves"]["need"])
        self.assertEqual(obj["lag"]["refuse"], [3, 4, 56])
        self.assertEqual(obj["seven"]["refuse"], [3, 4, 56, 64])
        self.assertEqual(len(obj["shelf_extras"]), 13)
        self.assertEqual(sum(bool(x) for x, t in obj["seven"]["prices"]), 21)

    def test_signed(self):
        data = past(61, "conflicts_paths")["signs"]
        raw = past(57, "freezepath")
        self.assertEqual(data["3.11.shuffle.2"]["tied"], -2)
        for name, obj in data.items():
            n = len(obj["addresses"])
            self.assertEqual(sum(c for p, c in obj["prices"]), 3**n)
            self.assertEqual(
                sorted(i for j, L in obj["orders"] for i in L), list(range(720))
            )
            for mask, goal, private in obj["failures"]:
                costs = [(q ^ goal) & mask for q, t in obj["orders"]]
                self.assertNotIn(0, costs)
                self.assertEqual(
                    [(v ^ goal) & mask for v in private],
                    [1 << j for j in range(n) if mask >> j & 1],
                )
            if name == "shared":
                continue
            labels = raw[name]["release"]
            for k, (A, mask, goal, receipts) in obj["examples"].items():
                self.assertEqual(mask.bit_count(), int(k))
                for v, order, masks, b, num in receipts:
                    self.assertEqual(
                        masks,
                        [
                            sum(1 << labels.index(x) for x in order[:j])
                            for j in range(1, 7)
                        ],
                    )
                    bits = [b >> (t - 1) & 1 for t in A[:-1]]
                    lab, time = A[-1]
                    bits.append(int(lab in order[:time]))
                    self.assertEqual(v, sum(c << i for i, c in enumerate(bits)))

    def test_seats(self):
        S = past(61, "conflicts_paths")["seats"]
        self.assertEqual(S["table"]["refuse"], [3, 4, 56])
        self.assertEqual(len(S["masks"]), len(set(S["masks"])))
        self.assertEqual(len(S["prices"]), 6)
        for b, n, m, lo, hi, subs in S["preview"]["bills"]:
            self.assertLessEqual(m, n)
            self.assertLessEqual(lo, hi)
            self.assertEqual(hi, max(i.bit_count() for i in subs))
            self.assertEqual(m, sum(k <= b for q, k, t in S["preview"]["upper"]))

    def test_true_insertion(self):
        for d in past(61, "conflicts_retire").values():
            order = {x: set(z) for x, ids, z in d["supports"]}
            self.assertEqual(len(order), sum(map(len, d["chains"])))
            self.assertEqual(len(d["chains"]), len(d["antichain"]))
            self.assertEqual(sorted(order), sorted(x for T in d["chains"] for x in T))
            for line in d["chains"]:
                self.assertTrue(all(y in order[x] for x, y in choose(line, 2)))
            for x, y in choose(d["antichain"], 2):
                self.assertNotIn(x, order[y])
                self.assertNotIn(y, order[x])
            self.assertEqual(sum(k for p, k in d["refusal_histogram"]), 1080)
            for i, (seq, replies) in enumerate(d["small"]):
                self.assertEqual([p[0] for p in seq], [40, 50])
                self.assertEqual(
                    [p[-1] for p in replies], [int(i != j) for j in range(4)]
                )
            self.assertEqual(d["rescue"][1], [1, 1116])

    def test_flags(self):
        D = past(61, "conflicts_flags")
        for n in range(1, 8):
            self.assertEqual(
                sum(r for s, m, e, j, r in D["trees"] if s == n),
                comb(2 * n - 2, n - 1) // n,
            )
        for n, m, e, j, r in D["trees"]:
            self.assertLessEqual(e, m)
            self.assertEqual(j + e, n // 2)
        for case in D["cases"].values():
            p = case["price"]
            self.assertTrue(all(x.bit_count() == p for x in case["marks"]))
            for x in case["marks"]:
                self.assertTrue(all((x >> u | x >> v) & 1 for u, v in case["edges"]))
            for s in range(case["jet"][0] + 1):
                a = sum(
                    v * comb(j, s) * (-1) ** (j - s)
                    for j, v in case["polynomial"]
                    if j >= s
                )
                self.assertEqual(a, case["jet"][1] if s == case["jet"][0] else 0)
        self.assertEqual(D["cases"]["odd_comb"]["price"], 3)
        self.assertEqual(D["cases"]["odd_comb"]["jet"], [0, 1])

    def test_paid_menu(self):
        D = past(61, "conflicts_menu")
        self.assertEqual([x[1] for x in D["plans"]], [612, 384, 246, 108, 36, 0, 12])
        self.assertEqual([x[0] for x in D["fresh"]], [612, 384, 246, 108, 36])
        self.assertEqual(D["plans"][-2][-1], [72] * 6)
        self.assertEqual(D["plans"][-1][-1], [69] * 6)
        self.assertEqual([x[0] for x in D["loss"][:4]], [840, 612, 438, 246])

    def test_one_more_path(self):
        D = past(61, "conflicts_paths")
        self.assertEqual(
            [x["prices"][15][0] for x in D["restricted"]["prices"]], [1, 1, 0]
        )
        self.assertEqual(sum(m for x, m in D["restricted"]["extra"]), 717)
        self.assertEqual(
            [x["prices"][7][0] for x in D["restricted"]["prices"]], [1, 0, 0]
        )
        for _, n, k, lo, hi, subs in D["seats"]["preview"]["bills"]:
            self.assertEqual((n, lo), (k, hi))
