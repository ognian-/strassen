"""Independent audit of compact LVII rightsets certificates."""

import json
import unittest
from itertools import pairwise, product

from composition.fiftyseven.rightsets import OUT, read


class Rights(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(OUT.read_text())
        cls.service = cls.data["service"]

    def test_withdrawals(self):
        C = read("beforerate")["questions"]["joint"]["catalogue"]
        for (bank, trees), depth in zip(
            self.service["primes"]["policies"], (4, 5), strict=True
        ):
            self.assertEqual(len(bank), 12 - depth)
            self.assertEqual(len(bank), len({C[i][0][2] for i in bank}))
            self.assertEqual({q[0] for q in trees}, set(bank[1:]))
            for (missing, T, F), x in product(trees, range(16)):
                a = T if C[bank[0]][1] >> x & 1 else F
                n = 1
                while isinstance(a, list):
                    j, L, R = a
                    self.assertNotEqual(j, missing)
                    self.assertIn(j, bank)
                    n += 1
                    a = L if C[j][1] >> x & 1 else R
                self.assertLessEqual(n, depth)
                self.assertEqual(a, x)

    def test_log(self):
        for tape in self.service["steering"]["series"]:
            self.assertEqual(len(tape), 10)
            for opening, _, limit, bill, total, fields in tape:
                self.assertLessEqual(limit, opening)
                self.assertLessEqual(bill, total)
                self.assertLessEqual(total, 144 * limit)
                self.assertEqual(bill, sum(fields[:3]) - fields[3])
        self.assertEqual(self.service["witness"][1][-1], [[3, 3, 1], [1, 3, 4]])
        self.assertEqual(
            [v[:6] for v in self.service["execution"]["rows"] if v[2] == 3],
            [[0, 1, 3, 1, 8, 11], [0, 2, 3, 1, 8, 11], [1, 1, 3, 1, 23, 11]],
        )
        self.assertEqual([q[1] for q in self.data["fold"]["banks"]], [364, 364])

    def test_transpositions(self):
        from composition.fiftysix.toruslocks import Board, switch

        board = Board()
        P = board.order
        for i, j, H, _, _, _, word in self.data["matrix"]["swaps"]["transpositions"]:
            self.assertEqual(len(word), 2 * (j - i) - 1)
            w = P
            h = 0
            for k in word:
                h = max(h, board.cross(w, k)[0])
                w = switch(w, k)
            self.assertEqual(H, h)
            self.assertEqual(w, P[:i] + (P[j],) + P[i + 1 : j] + (P[i],) + P[j + 1 :])
        self.assertEqual(len(self.data["matrix"]["partial"]), 8)

    def test_products(self):
        P = self.data["rank"]
        row = [r for d, *r in read("sevenlabels")["packed"] if d == 7][26]
        outputs = P["outputs"]
        for i, j in product(range(9), repeat=2):
            v = answer = 0
            for k, a in enumerate(row):
                if a >> i & 1 and a >> (9 + j) & 1:
                    v ^= 1 << k
                    answer ^= a >> 18
            used = sum(((m & v).bit_count() % 2) << k for k, m in enumerate(outputs))
            self.assertEqual(used, answer)
        self.assertEqual(P["live"], [9, 8, 10, 11])
        self.assertEqual(P["dependent"][1], [])

    def test_detour(self):
        from composition.fiftysix.toruslocks import Board, switch

        b = Board()
        P = b.order
        dest = P[:20] + (7, 20, 21, 4) + P[24:]
        direct = next(
            h
            for i, j, h, *_ in self.data["matrix"]["swaps"]["transpositions"]
            if (i, j) == (20, 23)
        )
        self.assertEqual(direct, 41)
        Q = P
        for i in [20, 21, 22, 20, 21, 20, 21]:
            self.assertLessEqual(b.cross(Q, i)[0], 40)
            Q = switch(Q, i)
        self.assertEqual(Q, dest)
        seen = {P}
        todo = [P]
        for w in todo:
            for i in range(20, 23):
                v = switch(w, i)
                if v not in seen and b.cross(w, i)[0] <= 39:
                    seen.add(v)
                    todo.append(v)
        self.assertEqual(len(seen), 12)
        self.assertNotIn(dest, seen)
        self.assertFalse(any(w.index(4) > w.index(7) for w in b.closure(P, 38)))

    def test_receipts(self):
        first, second = self.data["marks"]
        self.assertEqual(min(p for k, p in first["fixed"]), 20)
        self.assertEqual(min(p for k, j, p in second["pairs"]), 19)
        for t in (first, second):
            self.assertEqual(t["control"], [1, 4])
            peak = 0
            for path, v, bills in t["paths"]:
                if path[0] == 1:
                    labels = ["1", ("4" if t["fifth"] == 636 else "1")]
                else:
                    labels = ["3", "3"]
                self.assertLessEqual(len(bills), 2)
                for k, (_, credits) in enumerate(bills):
                    v -= credits.get(labels[k], 0)
                peak = max(v, peak)
            self.assertEqual(peak, 17)

    def test_mask_successors(self):
        from composition.fiftyseven.rightsets_eml import calendar

        e = self.data["eml"]
        a = e["unseeded"]
        self.assertEqual(a["pairs"], [["bjk", "bj", 65], ["dgk", "dg", 82]])
        self.assertEqual(a["allowed"], 2)
        D = a["final"]["codes"]
        _, H, _ = calendar(True)

        def price(s):
            name = "".join(
                k for k in s if k not in "acf" and (k not in "ko" or "o" not in s)
            )
            return D[("a" if set("ac") <= set(s) else "") + name]

        totals = [
            sum(
                n * sum((price(u) ^ price(v)).bit_count() for u, v in pairwise(p))
                for p, n in h.items()
            )
            for h in H
        ]
        self.assertEqual(totals, [0, 12, 162, 1537, 12340])
        self.assertEqual(sum(totals), a["final"]["total"])
        self.assertEqual(e["shared"]["counts"], {"feasible": 1, "empty": 80, "hall": 5})
        self.assertEqual(e["persistent"]["scores"], [[6140, 1], [6175, 1], [6178, 1]])
        _, base, late = e["persistent"]["late"][0]
        self.assertEqual(base + late[2], 6144)
