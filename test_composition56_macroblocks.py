"""Verify the finite cover by oriented interval unions and the actual calendars."""

import json
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from unittest import TestCase

from composition.fiftysix import macroblocks as M

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/macroblocks.json").read_text()
)


def trace(x, count):
    w = []
    for _ in range(count):
        w.append(str(x % 2))
        x = (3 * x + 1) // 2 if x & 1 else x // 2
    return "".join(w), x


def weight(x, count):
    w = 0
    for _ in range(count):
        if x & 1:
            w += 1
            x = x * 3 + 1
        x //= 2
    return w


class TestBlocks(TestCase):
    def test_intervals(self):
        for m, words in enumerate(M.offers()):
            for w, x, t, left, h in words:
                self.assertEqual(trace(x, m)[0], w)
                self.assertTrue(w.endswith("1") and "00" not in w)
                s = w.count("1")
                self.assertGreaterEqual(3 ** (40 * s), 2 ** (40 * m + 3 * (s + m)))
                self.assertGreaterEqual(3 ** (3 * s), 2 ** (3 * m + 2 * (s - t)))
                lo, hi = Q(left, M.D), Q(h, M.D)
                for b in map(int, w):
                    lo = (3**b * lo - (1 - b)) / 2
                    hi = (3**b * (hi + Q(1, 3**24)) - (1 - b)) / 2
                    self.assertTrue(Q(4, 1000) <= lo < hi <= Q(545, 100))
                self.assertTrue(1 <= lo < hi <= Q(9, 5))

    def test_cover(self):
        active = {(1, 0): [(M.D, M.TOP)]}
        for m, rows in enumerate(M.offers()[1:], start=1):
            a = 1 << m
            allowed = {pow(3, k, a) for k in range(1 << max(1, m - 2))}
            rest = {}
            for (v0, r0), missing in active.items():
                for v in (v0, v0 + a // 2):
                    if v not in allowed:
                        continue
                    for r in (r0, r0 + a // 2):
                        cuts = sorted(
                            (left, h)
                            for _w, x, t, left, h in rows
                            if any(left < b and j < h for j, b in missing)
                            and weight((v * x + r) % a, m) >= t
                        )
                        gaps = []
                        for j, b in missing:
                            for left, h in cuts:
                                if j >= b:
                                    break
                                if j < left:
                                    gaps.append((j, min(b, left)))
                                j = max(j, h)
                            if j < b:
                                gaps.append((j, b))
                        if gaps:
                            rest[v, r] = gaps
            active = rest
            if m == 15:
                # Directly try each joint high-bit lift, including omitted bit 17.
                for (u, t), gaps in active.items():
                    masks = ([5, 10] if u & 128 != (u & 2048) >> 4 else [9, 6]) + [
                        9,
                        2,
                        4,
                    ]
                    roots = [
                        (m, r, h, x, count)
                        for m in (16, 17)
                        for _, x, count, r, h in M.offers()[m]
                        if any(h > g and r < end for g, end in gaps)
                    ]
                    for mask in masks:
                        for g, end in gaps:
                            for m0, first, last, x, required in sorted(
                                roots, key=lambda a: a[1]
                            ):
                                if first > g or g >= last:
                                    continue
                                lifts = product(range(1 << (m0 - 15)), repeat=2)
                                if all(
                                    weight((u + 32768 * i) * x + t + 32768 * j, m0)
                                    >= required
                                    for i, j in lifts
                                    if mask >> (2 * (i % 2) + j % 2) & 1
                                ):
                                    g = last
                            self.assertGreaterEqual(g, end)
            if m == 16:
                self.assertEqual(set(active), {(17993, 41239)})
                self.assertTrue(
                    any(left * 9 < 16 * M.D < h * 9 for left, h in active[17993, 41239])
                )
        self.assertFalse(active)

    def test_fixed_alphabet(self):
        A, B, *extra = R["impossible"]
        self.assertEqual(dict(A[-1]), {0: 100, 5: 1, 6: 1, 9: 6})
        self.assertEqual(dict(B[-1]), {0: 92, 5: 2, 9: 6, 10: 2})

        def permits(row, split):
            return all(
                any(mask & h == h for mask, _ in row[-1]) for h in (split, 15 - split)
            )

        for split in range(1, 15):
            self.assertEqual(permits(B, split), split in (5, 10))
            for row in [A, *extra]:
                self.assertEqual(permits(row, split), split in (6, 9))
        for i in range(2):
            for j in range(15):
                self.assertTrue(
                    any(not ((row[i] ^ B[i]) >> j & 1) for row in [A, *extra])
                )

    def test_edge(self):
        k, diff, _seen, answers = R["direct"]
        V = 3**k
        A = 25 * V // 9 - 1 + diff
        for w in answers:
            self.assertEqual(len(w), 17)
            x = 0
            for i, t in enumerate(w):
                if str(trace(x, i)[1] % 2) != t:
                    x += 2**i
            y = V * x + A
            v, X = trace(x, 17)
            c, Y = trace(y, 17)
            self.assertEqual(v, w)
            j = k + c.count("1") - v.count("1")
            self.assertTrue(1 <= Q(Y - 3**j * X + 1, 3**j) - 1 <= Q(9, 5))

    def test_endpoints(self):
        for _K, bits, f, u, v, _cost in R["ten"]:
            x = int(u)
            count = elapsed = 0
            while elapsed < f:
                count += 1
                elapsed += 1 + x % 2
                x = (3 * x + 1) // 2 if x & 1 else x // 2
            a, x = trace(int(u), count)
            b, y = trace(int(v), count)
            self.assertEqual((a.count("1"), x), (b.count("1"), y))
            self.assertEqual(count + a.count("1"), f)
            self.assertEqual(int(u) - int(v), 123)
            h = peak = 1
            for t in reversed(a):
                h = (2 * h + int(t)) / Q(3 ** int(t))
                peak = max(peak, h)
            self.assertTrue(Q(1, 2) < (peak - 10) * 2**bits <= 1)
        for row in R["seventy"]:
            m, u, v, i, d, g = row["meeting"]
            a, x = trace(int(u), m)
            b, y = trace(int(v), m)
            self.assertEqual((a.count("1"), x), (b.count("1"), y))
            self.assertEqual(m + a.count("1"), row["ordinary"])
            self.assertEqual((i, d), (6, 3))
            self.assertTrue(a.endswith(row["word"]))
            self.assertTrue(Q(1, 2) < Q(g) * 2 ** row["bits"] <= 1)
