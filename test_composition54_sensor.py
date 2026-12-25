from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import comb
from unittest import TestCase

from composition.fiftyfour import _gates as gates
from composition.fiftyfour import _sender as se
from composition.fiftyfour.common import past
from composition.fiftyfour.rereads import check, parse, search


class SensorTests(TestCase):
    def test_histories(self):
        rows = past(54, "public")
        schedules = {}
        for persistent, k, _, law, [(start, cost, gain, s, U, a, b, t)] in rows["menu"]:
            if s not in schedules:
                _, origins, _ = se.channel(s)
                arr = Counter()
                pairs = {}
                for v, B in origins.items():
                    x = int(v[::-1], 2)
                    pairs[x] = max(B) ^ min(B)
                    self.assertEqual(
                        {63 - m: w for m, w in B.items()},
                        dict(origins["".join("01"[int(ch) ^ 1] for ch in v)]),
                    )
                for u in se.MESSAGES:
                    w = [u >> int(i) & 1 for i in s]
                    for i, j in combinations(range(11), 2):
                        v = int(
                            "".join(str(x) for l, x in enumerate(w) if l not in (i, j))[
                                ::-1
                            ],
                            2,
                        )
                        for name, p in zip(
                            ("uniform", "burst", "early"),
                            (1, 1 + 9 * (j == i + 1), (11 - i) * (11 - j)),
                            strict=True,
                        ):
                            arr[v, name] += p
                schedules[s] = arr, pairs
            arr, pairs = schedules[s]
            table, _, _, _ = rows["replays"][str([persistent, s, U, a, b, t])]
            need = {x & U for x, m in pairs.items() if m and not m & a}
            if persistent:
                need |= {(x ^ 1 << i) & U for x in need for i in range(9)}
            self.assertEqual(need, set(table))
            self.assertEqual(k, U.bit_count())
            both = []
            for x, m in pairs.items():
                scores = [b if x & U in need else a]
                if persistent:
                    scores.extend(
                        b if (x ^ 1 << i) & U in need else a for i in range(9)
                    )
                self.assertTrue(all(not m or m & y for y in scores))
                both.append(max(y.bit_count() for y in scores) * arr[x, law])
            self.assertEqual((start, cost, gain), ("0", sum(both), 0))

    def test_adaptive(self):
        for d in range(1, 5):
            n, rows = search(
                [
                    [v for v in range(1 << d) if v.bit_count() % 2 == i]
                    for i in range(2)
                ],
                d,
                True,
            )
            self.assertEqual(rows[0][0], 2 * d + 1)
        log = past(54, "rereads")
        self.assertEqual(
            [x[0] for x in log["forced"] if x[-1][1][0][0] > 8],
            ["01123221443", "01123303224"],
        )
        for s, b, _, (_, rows) in log["sender"]:
            for h, n, tree, *_ in rows:
                T = parse(iter(tree))
                self.assertEqual((h, 2 * n + 1), (8, len(tree)))
                for m, c in zip(se.MESSAGES, b, strict=True):
                    self.assertTrue(
                        all(check(T, m, i)[0] == int(c) for i in range(-1, h))
                    )

    def test_force(self):
        counts = Counter()
        for s, i, j, _, _, front in past(54, "circuits"):
            _, rows, _ = se.channel(s)
            for k, U, P, q in front:
                self.assertEqual(k, len(P))
                for v, C in rows.items():
                    A = max(C) ^ min(C)
                    bit = gates.evaluate(
                        gates.fold(int(v[::-1], 2), U), U.bit_count() - 1, P, q
                    )
                    self.assertTrue(not A or A >> (j if bit else i) & 1)
            counts[front[0][1].bit_count(), front[0][0]] += 1
        self.assertEqual(counts, {(5, 2): 6, (6, 2): 6})

    def test_source(self):
        c = past(54, "sourcebits")
        self.assertEqual(len(c["obstructions"]), 76)
        self.assertEqual([len(x[3][0][1]) for x in c["books"]], [2, 1, 2, 2])
        self.assertEqual(c["books"][2][3][0][:2], c["books"][3][3][0][:2])
        self.assertEqual(c["books"][2][3][0][2:], c["books"][3][3][0][2:][::-1])
        self.assertEqual([comb(6 - i, 3 - i) % 2 for i in range(4)], [0, 0, 0, 1])
        for _, n, k, _, tests in c["obstructions"]:
            self.assertEqual(n.bit_count(), k)
            self.assertEqual([x[0] for x in tests], [0, int(k == 9), 0])

    def test_breaks(self):
        cases = past(54, "feedback")["cases"]
        for tag, v in cases.items():
            prices = v["prices"]
            for t, (r, *_) in prices.items():
                for h in {
                    max(1, x + i)
                    for l in r
                    for x in l[:2]
                    if x is not None
                    for i in (-1, 0, 1)
                }:
                    best = min(
                        Q(p) + Q(t) * (d + g + a) + Q(u, h)
                        for n, w, p, u, d, g, a in v["costs"]
                    )
                    witness = [
                        Q(b) + Q(a, h)
                        for L, R, a, b, _ in r
                        if L <= h and (R is None or h <= R)
                    ]
                    self.assertEqual(set(witness), {best}, (tag, h, t))
        for law, life in (("uniform", 4203), ("burst", 4332), ("early", 27302)):
            r = cases[f"{law}/transient/0"]["prices"]["1/32"]
            self.assertEqual(r[2][0], life)
        self.assertEqual(cases["uniform/transient/0"]["prices"]["1/32"][1][0], 71)

    def test_erased(self):
        rows = past(54, "erased")
        self.assertEqual(len(rows), 225)
        self.assertEqual(sum(len(x[-1]) > 1 for x in rows), 19)
        for err, k, h, law, cap, A in rows:
            self.assertEqual(Q(A[0][0]), 0)
            for x, y in pairwise(A):
                self.assertGreater(y[2], x[2])
                self.assertLess(Q(x[0]), Q(y[0]))
                self.assertEqual(Q(y[1] - x[1], y[2] - x[2]), Q(y[0]))
            for _, _, _, _, U, a, b, book in A:
                self.assertEqual(U.bit_count(), k)
                self.assertLessEqual(max(a.bit_count(), b.bit_count()), h)
                self.assertLessEqual(sum(2 ** (7 - d) for _, d in book), 128)
                self.assertLessEqual(max(d + (q >= 0) for q, d in book), cap)
        self.assertEqual(
            [x[0] for x in next(a[-1] for a in rows if a[:5] == [0, 3, 2, "early", 3])],
            ["0", "174/245", "263/278"],
        )
