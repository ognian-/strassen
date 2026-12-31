import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.fiftynine import middle as m


class Middle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign59/middle.json").read_text()
        )
        cls.keys, cls.C = m.coords()

    def test_pentagon(self):
        ring = [0, 1, 7, 5, 2]
        cuts = []
        for i, j in zip(ring, ring[1:] + ring[:1]):
            for x, y in combinations([3, 4, 6], 2):
                k = {i, j, x, y}
                cuts.append(self.keys.index(k if 0 in k else set(range(8)) - k))
        (win,) = [o for o in self.data["kernel"]["orbits"] if o["worst"][1] == 1]
        self.assertEqual(win["selected"], sorted(cuts))
        self.assertEqual(win["count"], 56 * 12)
        for j in cuts:
            d, M = m.inverse(self.C, sorted(set(cuts) - {j}))
            self.assertEqual((d, min(map(abs, M[j]))), (1, 1))
            self.assertEqual(sum(sum(map(abs, row)) for row in M), 152)
            self.assertEqual(max(sum(map(abs, row)) for row in zip(*M)), 14)

    def test_odd(self):
        J = m.I[4:] + (11, 13, 14, 30)
        d, M = m.inverse(self.C, J)
        self.assertEqual(d, 3)
        self.assertTrue(any(x % 3 for line in M for x in line))
        k = self.data["kernel"]
        self.assertEqual(k["four"], [[0, 4496644], [1, 1474666], [2, 19581], [3, 94]])
        self.assertEqual(
            sum(x["count"] for x in k["orbits"] if x["worst"][0] == 1), 32928
        )

    def test_sidons(self):
        for row, d, r in zip(
            self.data["physical"], [2078371, 275396646, 108764447166], [12, 15, 19]
        ):
            self.assertEqual(row["drops"], d)
            s = [a + b for a, b in zip(row["sizes"], [0, 1, 1, 0])]
            demand = s[:]
            demand[0] += 1 + sum(m.comb(z, 2) for z in s)
            for i, j in combinations(range(4), 2):
                demand[i ^ j] += s[i] * s[j]
            self.assertEqual((max(demand) - 1).bit_length(), r)
        self.assertEqual([x[-1] for x in m.cm()], [32, 32, 16, 16, 32, 32])

    def test_cm_three(self):
        from itertools import permutations

        columns = ["0000", "1110", "1101", "1111", "0100", "1000", "1100", "1100"]
        a, b, c, d = [
            sum((t[i] == "1") << j for j, t in enumerate(columns)) for i in range(4)
        ]
        E = [x for x in range(256) if x.bit_count() % 2 == 0]

        def q(x, y):
            return (x & y).bit_count() % 2

        H = [x for x in E if not any(q(x, j) for j in (a, b, c, d))]
        self.assertEqual(len(H), 8)
        J = [x for x in E if not q(x, c) and not q(x, d)]
        self.assertEqual(len(J), 32)
        G = [next(x for x in J if 2 * q(x, a) + q(x, b) == i) for i in range(4)]

        def profile(x):
            return lambda m: sum(q(m, 1 << i | 1 << j) << i for i, j in enumerate(x))

        def rate(f):
            return len(set(map(f, J))) // len(set(map(f, H)))

        self.assertEqual(max(rate(profile(x)) for x in permutations(range(4, 8))), 2)

        def value(x):
            return int(not q(a, x) and not q(b, x)) - (-1) ** q(a ^ b, x) * int(
                not q(c, x) and not q(d, x)
            )

        U = {x: (-1) ** (x.bit_count() // 2 + (x >> 4).bit_count()) for x in E}
        W = {x: U[x] * value(x) for x in E}
        for x in E:
            self.assertTrue(all(value(x) == value(x ^ h) for h in H))
            self.assertEqual(sum(value(x ^ t) for t in G), 1)
        for x in set(range(256)) - set(E):
            self.assertEqual(
                sum((-1 if x >> i & 1 else 1) * W[x ^ (1 << i)] for i in range(8)), 0
            )
        # Three nonempty sets of extensions can still have incompatible signs.
        bits = ["000", "000", "111", "001", "011", "101"]
        A, B, C = [
            sum((t[i] == "1") << j for j, t in enumerate(bits)) for i in range(3)
        ]
        small = lambda x: (x & 7).bit_count() == (x >> 3).bit_count()
        self.assertEqual(
            [[k for k in (0, 1) if small(v ^ (k * C))] for v in (A, B, A ^ B)],
            [[0], [0], [1]],
        )
        ring = [0, 2, 3, 1]
        tags = [(4 + t, t, -1) for t in range(4)] + [(0, 0, 1)]
        for t in range(1, 4):
            tags.extend([(t, ring[t], 1), (t, ring[t], 1), (t, t ^ ring[t], -1)])
        self.assertEqual(len(tags), 14)
        for i in range(1, 8):
            holes = [
                j
                for j in range(4)
                if not sum(e * (-1) ** (q(g, i) + q(z, j)) for g, z, e in tags)
            ]
            self.assertEqual(holes, [1, 2, 3] if i == 4 else [0])
