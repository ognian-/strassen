"""Compare the six extra calculations with both physical tapes."""

import unittest
from itertools import combinations

from composition.fiftynine import shiftcaps as s
from composition.fiftyseven.rightsets import read


class Survivors(unittest.TestCase):
    def test_packed_repeat(self):
        from composition.fiftyfour._borrow import Routes
        from composition.fiftysix.firstvacancy import supplies
        from composition.fiftysix.latepacking import INDEPENDENT
        from composition.fiftythree.owners import sources

        P, plans = sources()
        self.assertIn(185, INDEPENDENT)
        for j, plan in enumerate(plans):
            masks, _, fresh = supplies(Routes(P, plan))
            self.assertEqual(masks[60:62], [{62, 185}, {33, 144, 185}])
            self.assertEqual([i for i, M in enumerate(masks) if 185 in M], [60, 61])
            self.assertIn(207, INDEPENDENT)
            self.assertEqual([i for i, M in enumerate(masks) if 207 in M], [65, 66])
            for name, date in [(144, 61), (117, 66), (198, 68), (211, 75), (172, 54)]:
                self.assertEqual([i for i, M in enumerate(masks) if name in M], [date])
                self.assertFalse(
                    any(M.intersection(INDEPENDENT) for M in fresh if name in M)
                )
            for path, earlier, _, price, _ in read("firstvacancy")[j]["rows"]:
                self.assertFalse({60, 61} & set(earlier))
                self.assertGreaterEqual(price[-1] + (8 if path[-1] == 170 else 4), 116)

    def test_calendar_neighbourhoods(self):
        from functools import reduce
        from operator import xor

        # Return the distance-three and neighbourhood counts to paid stops.
        four = [0, 26, 21, 15]
        front = [
            i for i in range(32) if (i >> 2).bit_count() % 2 == 0 and i not in four
        ]
        simplex = [
            sum(((i & j).bit_count() % 2) << (j - 1) for j in range(1, 7))
            for i in range(8)
        ]
        long = [
            i
            for i in range(128)
            if not reduce(xor, (j + 1 for j in range(7) if i >> j & 1), 0)
        ]
        cases = [
            (3, [1] + list(range(2, 7)) * 2 + [0, 7], 11, 6),
            (4, list(range(1, 12)) + [0, 15], 11, 4),
            (5, front[:9] + four, 9, 2),
            (6, simplex[:5] + simplex, 5, 1),
            (7, long[:13], 0, 0),
        ]
        for n, code, protected, maximum in cases:
            self.assertEqual(len(code), 13)
            self.assertEqual(maximum, (13 * (n + 1) - 1) // (1 << n))
            worst = 0
            for v in range(1 << n):
                dates = [i for i, x in enumerate(code) if (v ^ x).bit_count() <= 1]
                for goal in dates:
                    for broken in [-1, *range(protected, 11)]:
                        cost = 0
                        stop = dates[-1]
                        for t in dates[:-1]:
                            self.assertLess(t, protected)
                            cost += 1
                            if (goal <= t) != (t == broken):
                                stop = t
                                break
                        self.assertEqual(stop, goal)
                        worst = max(worst, cost)
            self.assertEqual(worst, maximum)

    def test_blocks(self):
        from itertools import pairwise

        rows = s.atlas()[1]

        def signed(index):
            return rows[index.bit_length() - 1] if index else (0,) * 30

        for item in read("resets", 58):
            w = item["source"]
            gates = [i for i, (a, b) in enumerate(pairwise(w)) if abs(a - b) == 8]
            old = s.native(w)
            # Solve each dual evaluation simultaneously over the integers.
            M = [
                list(signed(h)) + [int(i == j) for j in gates]
                for i, h in enumerate(old)
            ]
            for c in range(30):
                for i in range(c + 1, len(M)):
                    while M[i][c]:
                        f = M[c][c] // M[i][c]
                        M[c], M[i] = (
                            M[i],
                            [x - f * y for x, y in zip(M[c], M[i], strict=True)],
                        )
                self.assertEqual(abs(M[c][c]), 1)
                M[c] = [M[c][c] * x for x in M[c]]
                for i in range(c):
                    M[i] = [x - M[i][c] * y for x, y in zip(M[i], M[c], strict=True)]
            self.assertFalse(any(any(v) for v in M[30:]))
            dual = [v[:30] for v in list(zip(*M, strict=True))[30:]]

            def evaluate(h, dual=dual):
                return [
                    sum(x * y for x, y in zip(signed(h), t, strict=True)) for t in dual
                ]

            for i, h in enumerate(old):
                self.assertEqual(evaluate(h), [int(i == j) for j in gates])
            support = []
            for i in gates:
                v = w[:i] + [w[i + 1], w[i]] + w[i + 2 :]
                new = s.native(v)
                for j, a in zip(gates, evaluate(new[i]), strict=True):
                    if a:
                        self.assertNotEqual(i, j)
                        support.append((i, j, a))
            self.assertEqual(len(support), {12: 0, 13: 2, 14: 3}[item["peak"]])
            self.assertTrue(all(a % 2 for i, j, a in support))
            if item["peak"] == 13:
                self.assertEqual(
                    sorted(
                        (
                            len({x for x, y, a in support}),
                            len({y for x, y, a in support}),
                        )
                    ),
                    [1, 2],
                )
            elif item["peak"] == 14:
                self.assertEqual(len({v for x, y, a in support for v in (x, y)}), 6)
            print(item["peak"], support)

    def test_interpolation(self):
        from fractions import Fraction
        from math import comb

        def reserve(n, units):
            r = n.bit_length()
            return 1 + sum(
                min(comb(n, k) * 2 ** (n - k), int(units * comb(n - r, k - r)))
                for k in range(r, n)
            )

        gap = 3**14 - 2**22
        self.assertTrue(reserve(14, 1778) < gap <= reserve(14, 1779))
        self.assertEqual(reserve(14, 1092), 467769)
        self.assertEqual((1779 * 15 - 2**14 + 1) // 2, 5151)

        def P(n, s):
            x, y = 0, 0
            for i in range(n + 1):
                u = x + comb(n, i)
                v = u + comb(n, i + 1)
                if s <= u:
                    return y + Fraction((s - x) * (v - y), u - x)
                x, y = u, v
            raise AssertionError

        prev = [0, 1]
        for n in range(1, 9):
            count = 1 << n
            bound = [P(n, i) for i in range(count + 1)]
            for i in range(count // 2 + 1):
                self.assertTrue(
                    all(prev[i] + max(i, prev[j]) >= bound[i + j] for j in range(i + 1))
                )
            prev = bound
        self.assertEqual(P(16, 32768), 44923)
        used = (gap + 255) // 256
        self.assertEqual(used, 2300)
        self.assertEqual((56 * used**2 + 2**14 - 1) // 2**14 - 7 * used // 2, 10032)
        load = gap - sum(comb(14, k) * 2 ** (14 - k) for k in range(8, 15))
        self.assertEqual(load, 313088)
        big, small = [sum(comb(14 - d, k - d) for k in range(d, 8)) for d in (4, 5)]
        self.assertEqual((big, small), (176, 46))
        self.assertLess(1594 * (big - small) + used * small, load)
        self.assertEqual(999 * 15 + P(14, 596), 16708)
        self.assertLess(1599 * (big - small - 1) + used * small + 999, load)
        units = Fraction(16 * (65536 - 24310), 11)
        self.assertEqual(reserve(16, units), 9463102)
        self.assertLess(reserve(16, units), 3**16 - 2**25)

    def test_nine(self):
        long_pairs = min(
            sum((u ^ v).bit_count() >= 3 for u, v in combinations(f, 2))
            for f in combinations(range(16), 10)
        )
        self.assertEqual(long_pairs, 12)
        size = max(
            s for s in range(513) if (10 * s) ** 2 <= 32 * (10 * s + s * (s - 1) * 2)
        )
        self.assertEqual(size, 7)
        floor = []
        for b in range(513):
            g = 512 - b
            overlaps = max(0, -(-(long_pairs * g - 45 * b) // size))
            floor.append(max(12800 + 4032 - g, 18848 - 6 * g - b + overlaps))
        self.assertEqual(min(floor), 16401)

    def test_twelve(self):
        from fractions import Fraction
        from functools import reduce
        from itertools import product
        from operator import xor

        centers = [
            w
            for w in range(8192)
            if w.bit_count() % 2
            and reduce(xor, (i for i in range(13) if w >> i & 1), 0) == 0
        ]
        even = {w ^ (1 << i) for w in centers for i in range(13)}
        self.assertEqual((len(centers), len(even)), (256, 256 * 13))
        faces = {(0, 2, j) for j in range(2)} | {(1, j, 2) for j in range(2)}
        released = {client: [] for client in product(range(3), repeat=3)}
        for client in released:
            released[client] = [
                t
                for t in faces
                if all(x == 2 or x == y for x, y in zip(client, t, strict=True))
            ]
        self.assertEqual(sum(bool(x) for x in released.values()), 11)
        for t in faces:
            odd = sum(Fraction(1, len(a)) for a in released.values() if t in a)
            self.assertEqual(odd * Fraction(3, 2) ** 6, Fraction(8019, 256))
        for v in product(range(2), repeat=3):
            removed = sum(
                Fraction(1, 2 ** client.count(2))
                for client, a in released.items()
                if a and all(x == 2 or x == y for x, y in zip(client, v, strict=True))
            )
            residual = Fraction(3, 2) ** 12 - removed * Fraction(3, 2) ** 6 / 8
            self.assertEqual(residual, Fraction(3**12 - 8019, 4096))
            self.assertLess(residual, 128)

    def test_change_arithmetic(self):
        from collections import Counter

        for cap in (11, 10):
            w = read("shallow", 57)["open_upper"][str(cap)]["word"]
            pairs = {s.split(w[:i] + w[i + 1 :]) for i in range(len(w))}
            distribution = Counter()
            for a, b in sorted(pairs):
                _, label, _, _, route = s.merge(a, b, cap, "Q", max_nodes=150000)
                distribution[label] += 1
                self.assertIsNone(route)
            self.assertEqual(
                distribution,
                {"height": 20, "exclusion": 15}
                if cap == 11
                else {"height": 25, "exclusion": 16},
            )
            self.assertEqual(len(pairs), 35 if cap == 11 else 41)

    def test_control(self):
        report = read("secondstart", 59)
        starts = report["origins"]
        self.assertEqual(
            [x[:2] for x in starts], [[[2, 0], 1932702822], [[15, 24], 155951449]]
        )
        for t, n, visited, rank, *extras in starts:
            self.assertEqual(rank, 0)
            if extras:
                word, a, b = extras
                d = sum(t)
                self.assertEqual(a, s.checked(word, 13))
                self.assertEqual(b, s.checked(word[d:] + word[:d], 13))
        self.assertEqual(len(report["open"]), 4)
        for i, n, status, v, r, w, c in report["open"]:
            self.assertGreater(v, 2400)
            self.assertEqual(status, "exclusion")
            if w:
                self.assertEqual(s.checked(w, 10), c)


if __name__ == "__main__":
    unittest.main()
