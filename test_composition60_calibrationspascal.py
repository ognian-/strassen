"""Independent traversal thresholds and physical schedule checks."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, pairwise
from math import gcd

import numpy as np

from composition.fortyseven.common import past
from test_composition59_sharedlengths import packwords, rankword


class Choices(unittest.TestCase):
    def test_paid_horizons(self):
        new = past(60, "calibrationsrotate")
        trials = past(60, "calibrationscalls")
        old = past(59, "rotpair")
        control = {(i, q): r for i, q, r in old["runs"]}
        self.assertEqual(len(control), 7)
        self.assertEqual(old["compared"], trials["compared"])
        self.assertEqual(len(new), 240)
        kinds = Counter()
        reserve = Counter()
        for (i, q, row), (j, r, p, w, f, caps, span) in zip(
            new, trials["records"], strict=True
        ):
            self.assertEqual((i, q), (j, r))
            if (i, q) in control:
                self.assertEqual(row, control.pop((i, q)))
            n, D, _, _, _, V = row
            self.assertEqual(
                [z[5] for z in V],
                [
                    0,
                    2 + (n - 3).bit_length(),
                    2 + 2 * (n - 3).bit_length(),
                    2 + 2 * (n - 3).bit_length(),
                    2 * n - 1,
                ],
            )
            for k, v in enumerate(V):
                self.assertEqual(v[6], 4096 * v[0] + 32 * v[5] * D)
                if span[k]:
                    a, b = span[k][2:]
                    kinds[k] += 1
                    for t in (a - 1, a) if b is None else (a - 1, a, b, b + 1):
                        z = [t * c[0] + 32 * c[5] * D for c in V]
                        if t > 0:
                            self.assertEqual(
                                z[k] < min(z[:k] + z[k + 1 :]),
                                t >= a and (b is None or t <= b),
                            )
                if caps[k]:
                    reserve[k] += 1
            cost = [z[9] for z in V]
            self.assertEqual(cost[p] - min(cost), f)
            if p == 3:
                self.assertNotIn(3, w)
        self.assertFalse(control)
        self.assertEqual([kinds[x] for x in range(5)], [240, 240, 184, 25, 240])
        self.assertEqual([reserve[x] for x in range(5)], [240, 240, 214, 25, 240])

    def test_length_menus(self):
        data = past(60, "calibrationsmenus")
        old = past(59, "sharedlengths")
        sizes = list(combinations(old["widths"], 2))
        self.assertEqual(
            [len(x[1]) for x in data["plans"]], [1, 1, 1, 1, 2, 2, 4, 4, 4, 4, 4]
        )
        for k, (price, schedules, steps, moves) in enumerate(data["plans"], 1):
            self.assertEqual(price, old["menus"][k - 1][0])
            self.assertEqual(len({tuple(w) for w in schedules}), len(schedules))
            for s, V in zip(schedules, steps, strict=True):
                self.assertEqual(len(set(s)), k)
                self.assertEqual(sum(old["grid"][q][j] for j, q in enumerate(s)), price)
                for order, gaps in zip(data["orders"], V, strict=True):
                    self.assertEqual(
                        gaps,
                        [
                            sum(sizes[s[j]][n] != sizes[s[l]][n] for n in range(2))
                            for j, l in pairwise(order)
                        ],
                    )
            if moves:
                self.assertEqual(min(m[-1] for m in moves), 2 if k <= 6 else 1)

    def test_swaps(self):
        W = past(60, "calibrationsmenus")["witness"]
        files = past(54, "pascaldata")
        pairs = list(combinations(past(59, "sharedlengths")["widths"], 2))
        signs = Counter()
        self.assertEqual(len(W), 52)
        for j, i, z, S, (h, (b, t)), moves in W:
            n = files[j][2]
            self.assertEqual(sum(r[0] for r in S), n)
            for k, change, (hh, (a, m)) in moves:
                self.assertNotEqual(h, hh)
                self.assertEqual([x[0] for x in change], [S[k + 1][0], S[k][0]])
                T = S[:k] + change + S[k + 2 :]
                self.assertEqual(T[-1], S[-1])
                self.assertEqual(
                    8
                    + sum(
                        4 + 8 * ((d * (u + v) + 22 * e + 63) // 64)
                        for d, _, u, v, e in T
                    ),
                    z,
                )
                words = 2 * n
                for d, _, u, v, e in T:
                    s = u + v
                    splits = (
                        (d * s + 22 * e + 63) // 64 - 1 - (d - 1) * gcd(64, s) // 64
                    )
                    splits -= sum((d * s + 22 * l) % 64 == 0 for l in range(e))
                    words += e + splits
                self.assertEqual(m[1], words)
                signs[int(words < t[1]) - int(words > t[1])] += 1
                if j == 2 and i == 18 and k == 3:
                    X = (
                        np.frombuffer(bytes.fromhex(files[j][3]), dtype="<i2")
                        .astype(np.int64)
                        .reshape(-1, 2)
                    )
                    R = rankword(T, *pairs[i])
                    blob, reads, _ = packwords(X, *pairs[i], T, R[2])
                    self.assertEqual(sha256(blob).hexdigest(), hh)
                    self.assertEqual(reads + 1 + (R[1] + 4) // 5, 19133)
                    self.assertEqual(reads + a[1], 19133)
        self.assertEqual(signs, {0: 70, 1: 12, -1: 25})

    def test_schedule_prices(self):
        D = past(60, "calibrationsties")
        data = past(60, "calibrationsmenus")
        pairs = list(combinations(past(59, "sharedlengths")["widths"], 2))
        source = past(54, "pascaldata")
        rows = D["files"]
        self.assertEqual(len(rows), 52)
        self.assertEqual(sum(sum(n for k, n in r[6]) for r in rows), 3323)
        self.assertEqual(sum(len(r[6]) > 1 for r in rows), 3)
        self.assertEqual(sum(r[3] > r[5] for r in rows), 35)
        self.assertEqual(sum(r[4] > r[5] for r in rows), 31)
        for j, i, z, s, local, w, lengths, digest, word in rows:
            self.assertLessEqual(w, local)
            self.assertIn(len(word), dict(lengths))
            n = source[j][2]
            self.assertEqual(sum(r[0] for r in word), n)
            count, bits, rank = rankword(word, *pairs[i])
            self.assertLess(rank, count)
            touched = 1 + (bits + 4) // 5
            size = 8
            for d, _, u, v, e in word:
                q = u + v
                size += 4 + 8 * ((d * q + 22 * e + 63) // 64)
                touched += 2 * d + e
                touched += sum(i * q % 64 + q > 64 for i in range(d))
                touched += sum((d * q + 22 * i) % 64 + 22 > 64 for i in range(e))
            self.assertEqual((z, w), (size, touched))
            if (j, i) == (9, 417):
                X = (
                    np.frombuffer(bytes.fromhex(source[j][3]), dtype="<i2")
                    .astype(np.int64)
                    .reshape(-1, 2)
                )
                blob, reads, _ = packwords(X, *pairs[i], word, rank)
                self.assertEqual(
                    (len(blob), reads + 1 + (bits + 4) // 5, sha256(blob).hexdigest()),
                    (z, w, digest),
                )
                self.assertEqual((w, local - w), (117527, 116))
        for index, (bills, windows) in enumerate(D["menus"]):
            table = {(j, i): r[index] for j, i, _, *r in rows}
            self.assertEqual(
                bills,
                [
                    [z, min(sum(table[j, i] for j, i in enumerate(p)) for p in plans)]
                    for z, plans, _, _ in data["plans"]
                ],
            )

            def edges(p, bills=bills):
                S = [Q(z) + p * w for z, w in bills]
                return max(
                    [Q(0)] + [(S[4] - S[j]) / (j - 4) for j in range(5, 11)]
                ), min((S[j] - S[4]) / (4 - j) for j in range(4))

            lo, hi = windows[4]
            self.assertEqual(lo, ["1/63", "2/127", "1/35"][index])
            self.assertEqual(hi, "7/5" if index == 2 else None)
            for p in [Q(lo)] + ([Q(hi)] if hi else []):
                a, b = edges(p)
                self.assertEqual(a, b)
            a, b = edges(Q(1, 32))
            self.assertTrue(a < 75 < b)
            self.assertEqual(a < 73 < b, index < 2)
