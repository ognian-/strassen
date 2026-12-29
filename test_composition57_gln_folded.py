"""Independent arithmetic and switch tests for folded Boolean experiments."""

import unittest
from itertools import product
from math import comb

from composition.lvii_pilot.gln import folded as f


def determinant(A):
    B = [list(row) for row in A]
    sign = unit = 1
    for i in range(len(B) - 1):
        m = next(j for j in range(i, len(B)) if B[j][i])
        if m != i:
            sign = -sign
            B[m], B[i] = B[i], B[m]
        for j in range(i + 1, len(B)):
            for k in range(i + 1, len(B)):
                r = B[i][i] * B[j][k] - B[j][i] * B[i][k]
                assert not r % unit
                B[j][k] = r // unit
        unit = B[i][i]
    return sign * B[-1][-1]


def binary_rank(M):
    bank = {}
    for v in M:
        w = sum((z % 2) << i for i, z in enumerate(v))
        while w:
            x = w & -w
            if x not in bank:
                bank[x] = w
                break
            w ^= bank[x]
    return len(bank)


class FoldedTests(unittest.TestCase):
    def test_degree_bound(self):
        for n in range(2, 7):
            x = (1 << n) - 1
            o = 1 << (n - 1)
            for d in range(2, n + 1):
                c, t = f.degree_data(n, d)
                labels = [s for s in range(x + 1) if s.bit_count() <= d]
                rows = [
                    [int(a & s == s) for s in labels] for a in (0, x, *f.bits(o - 1))
                ]
                for p in [(a, a ^ x) for a in c] + t:
                    rows.append([int(all(s & b for b in p)) for s in labels])
                self.assertEqual(len(labels), len(rows))
                z = sum(comb(n - 1, k) for k in range(2, d + 1))
                self.assertEqual(binary_rank(rows), len(rows) - z)
                self.assertEqual(abs(determinant(rows)), 1 << z)
                # Compare the selected readings to *all* legal partition contrasts.
                full = rows[: n + 1] + [
                    [int(all(s & b for b in p)) for s in labels]
                    for p in f.partitions(n)
                    if len(p) >= 2
                ]
                self.assertEqual(binary_rank(full), len(rows) - z)
                for a in labels:
                    g = [int(a & b == a) for b in range(1 << n)]
                    f.truncated(g, d)

    def test_minimum_switches(self):
        for n in range(2, 7):
            x = (1 << n) - 1
            o = 1 << (n - 1)
            for d in range(2, n + 1):
                r = f.truncated(f.sample(n, d), d)[5]
                if r == 2:
                    g = [
                        int(z & (o + 1) == o + 1) - int(bool(z & o))
                        for z in range(x + 1)
                    ]
                elif r == 3:
                    g = [int(z == 3) - int(z == 4) for z in range(x + 1)]
                else:
                    g = [
                        (-1) ** (z & 1)
                        if all((z >> i) & 1 != (z >> (i + 1)) & 1 for i in range(r - 1))
                        else 0
                        for z in range(x + 1)
                    ]
                # Unsigned indicators also work for some r. Use a constant sign consistent with
                # the **odd** number of successive differences.
                self.assertTrue(any(g))
                for a in (0, x, *f.bits(o - 1)):
                    self.assertEqual(g[a], 0)
                c = g.copy()
                for b in f.bits(x):
                    for j in range(x + 1):
                        if j & b:
                            c[j] -= c[j ^ b]
                self.assertLessEqual(
                    max(i.bit_count() for i, u in enumerate(c) if u), d
                )
                for p in f.partitions(n):
                    if f.price(p, n) < r:
                        self.assertEqual(f.contrast(g, p), 0)

    def test_prefix(self):
        for n in range(1, 7):
            stop = (1 << n) - 1
            for d in range(n + 1):
                ids = [
                    s for s in range(1 << n) if (f.internal(s) & stop).bit_count() <= d
                ]
                for i in ids:
                    g = f.interpolate({a: int(a == i) for a in ids}, n, d)
                    self.assertEqual([g[a] for a in ids], [int(a == i) for a in ids])

    def test_unions(self):
        first = [0, 2, 2, 0, 2, 0, 0, 0]
        second = [0, 0, 0, 1, 0, 1, 1, 0]

        def obs(g):
            u = [sum(a for s, a in enumerate(g) if s & x) for x in range(8)]
            for p in f.partitions(3):
                self.assertEqual(
                    f.contrast(u, p),
                    (-1) ** (len(p) + 1) * f.hit(dict(enumerate(g)), p),
                )
            return [u[i] for i in (1, 2, 4)] + [
                f.contrast(u, p) for p in f.partitions(3) if len(p) > 1
            ]

        a, b = obs(first), obs(second)
        self.assertNotEqual(a, b)
        self.assertTrue(all((u - v) % 2 == 0 for u, v in zip(a, b, strict=True)))
        for g in product((0, 1), repeat=7):
            obs([0, *g])
        s, c, t = f.encode(a + [2])
        t[3] += 1
        with self.assertRaises(ValueError):
            f.decode(s, c, t)

    def test_actual_lattices(self):
        for m, r in ((6, [0, 1, 2]), (7, [0, 6, 19, 22])):
            _, fs = f.columns(m)
            bank, levels, err = f.reduce_rows(f.batches(m, fs))
            self.assertFalse(err)
            self.assertEqual([b for a, b in levels[: len(r)]], r)
            P = [f.decoder(s, 2 * m) for s in bank]
            self.assertEqual(
                abs(determinant([[f.hit(g, p) for g in fs] for p in P])), 1 << len(fs)
            )
            for a in range(2 * m):
                p = f.release.loops([(i + a) % (2 * m) for i in range(2 * m)])
                self.assertFalse(any(f.hit(g, p) for g in fs))


if __name__ == "__main__":
    unittest.main()
