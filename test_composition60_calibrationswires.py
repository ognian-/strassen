"""Independent address counts, actual rows and projection checks."""

import unittest
from collections import Counter
from itertools import combinations, product
from math import gcd, prod

from composition.fiftynine.gocstepphi import operator
from composition.fiftyseven._magnitudes import cells
from composition.fortyseven.common import past


def rank(rows, p=101):
    base = {}
    for row in rows:
        a = [x % p for x in row]
        for j, c in base.items():
            if a[j]:
                a = [(x - a[j] * y) % p for x, y in zip(a, c, strict=True)]
        if any(a):
            k = next(k for k, x in enumerate(a) if x)
            base[k] = [x * pow(a[k], -1, p) % p for x in a]
    return len(base)


def filtered(x, y):
    return {
        r
        for (i, j, k, l), r in operator().items()
        if x >> i & 1 and x >> j & 1 and y >> k & 1 and y >> l & 1
    }


class Cells(unittest.TestCase):
    def test_graph(self):
        profiles = past(60, "calibrationscells")["panels"]
        self.assertEqual([p["words"] for p in profiles], [351, 0])
        shapes = Counter()
        for d, words in profiles[0]["classes"]:
            self.assertEqual(d, 8)
            for w in words:
                _, bits = cells(5, w)
                E = {(i, j) for (i, j), e in bits.items() if e[-1]}
                self.assertEqual(len(E), 7)
                deg = [
                    tuple(sorted(sum(z[k] == j for z in E) for j in js))
                    for k, js in enumerate((range(5), range(5, 8)))
                ]
                shapes[tuple(deg)] += 1
                J = {j for _, j in E}
                U = [J - {j for i, j in E if i == k} for k in {i for i, _ in E}]
                self.assertTrue(
                    all(not (a & b) or a == b for a, b in combinations(U, 2))
                )
        self.assertEqual(
            shapes,
            {
                ((1, 1, 1, 2, 2), (2, 2, 3)): 176,
                ((1, 1, 1, 1, 3), (1, 1, 5)): 9,
                ((0, 0, 2, 2, 3), (1, 3, 3)): 6,
            },
        )
        self.assertEqual(past(60, "calibrationscells")["small"], [[1, 1]])

    def test_representatives(self):
        p = past(60, "calibrationscells")["panels"][0]
        r = past(60, "calibrationslift")
        self.assertEqual(len(r), 32)
        self.assertEqual(
            Counter(z[0] for _, _, _, z in r), {"empty": 10, "avoid": 17, "live": 5}
        )
        self.assertEqual(sum(m for _, _, m, z in r if z[0] == "live"), 21)
        for i, c in [(2, "g"), (17, "d"), (24, "f"), (28, "g")]:
            self.assertIn(c + "**2 + 1", r[i][-1][1])
        self.assertIn("g**4 - 4*g**3 + 7*g**2/2 + g + 1/2", r[30][-1][1])
        # Five evaluations uniquely certify the two degree-four polynomials.
        for g in range(-2, 3):
            z = g - 1
            self.assertEqual(
                8 * (2 * g**4 - 8 * g**3 + 7 * g * g + 2 * g + 1),
                (4 * z * z - 5) ** 2 + 7,
            )
        self.assertEqual([x[1] for x in r], [words[0] for _, words in p["classes"]])
        self.assertTrue(all(n == 5 and len(status) > 0 for n, _, _, status in r))


class Masks(unittest.TestCase):
    def test_independent_evaluations(self):
        roots = [i for i in range(101) if (i * i - i - 1) % 101 == 0]
        V = [
            [
                prod(x for x, q in zip(z, t, strict=True) if q) % 101
                for t in product(range(2), repeat=4)
            ]
            for z in product(roots, repeat=4)
        ]
        self.assertEqual(rank(V), 16)
        self.assertEqual(
            [rank(filtered(*m)) for m in ((31, 31), (95, 31), (31, 95), (96, 96))],
            [3, 7, 7, 15],
        )
        W = [filtered(*m) for m in product([63, 95], repeat=2)]
        for m, width, *_ in past(60, "calibrationsunions")["reports"]:
            A = set.union(*(w for i, w in enumerate(W) if m >> i & 1))
            self.assertEqual(rank(A), width)
        for A in W:
            rows = [
                [sum(x * y for x, y in zip(v, w, strict=True)) % 101 for v in V]
                for w in A
            ]
            self.assertTrue(any(all(r) for r in rows))
            self.assertEqual(
                rank(
                    (
                        [x * y for x, y in zip(u, v, strict=True)]
                        for u, v in product(rows, repeat=2)
                    )
                ),
                15,
            )

    def test_denominators(self):
        W = [filtered(*m) for m in product([63, 95], repeat=2)]
        data = past(60, "calibrationsunions")
        for m, (h, slope, M) in data["three"].items():
            f = [
                sum((s ** (j + l)) * R[i * 2 + k] for s, R in enumerate(M, slope))
                for i, j, k, l in product(range(2), repeat=4)
            ]
            self.assertTrue(all(u * x == v * w for u, v, w, x in M))
            for idx, A in enumerate(W):
                if int(m) >> idx & 1:
                    self.assertTrue(
                        all(
                            sum(x * y for x, y in zip(f, row, strict=True))
                            in (0, 5 * h)
                            for row in A
                        )
                    )
        self.assertEqual(len(data["mod3"]), 9)
        for r, a, v in data["mod3"]:
            self.assertTrue(any(v))
            self.assertEqual(
                v[0], (r * (1 + 2 * r + 2 * a) - (1 + r + a) * (1 + r)) % 3
            )
        self.assertEqual(
            [x[2] for x in data["reports"]],
            [2, 4, 4, 4, 4, 5, 5, 4, 4, 5, 5, 5, 5, 5, 6],
        )

    def test_full_census(self):
        data = past(60, "calibrationssupport")
        self.assertEqual(sum(r[2] for r in data["levels"]), 127**2)
        for c, h, _, _ in data["levels"]:
            self.assertEqual(h, sorted(set(h)))
            self.assertIn(c, (3, 7, 15))
            self.assertLessEqual(h[-1], c)


class Polar(unittest.TestCase):
    def test_projections(self):
        d = past(60, "calibrationspolar")
        self.assertEqual(
            d["ranks"], [[49, [0, 0, 3]], [77, [0, 0, 6]], [112, [0, 0, 12]]]
        )
        self.assertEqual([x[-1] for x in d["marks"]], [0, 0, 3, 2, 0, 0])
        self.assertEqual(
            [max(v for v, count in x if count) for x in d["separated"]],
            [0, 0, 1, 1, 2, 2, 3, 4],
        )
        self.assertEqual(len(d["lifts"]), 6)
        for s, (lift, (U, V)) in enumerate(
            zip(d["lifts"], d["projections"], strict=True)
        ):
            self.assertEqual(len(lift), 4)
            self.assertEqual(rank([*U]), 2)
            self.assertEqual(rank([*V]), 2)
            for x, y in lift:
                self.assertTrue(
                    all(
                        x[i] == x[i + 6] and x[i + 2] == x[i + 4] == 0
                        for i in [0, 1, 8, 9]
                    )
                    or all(
                        y[i] == y[i + 9] and y[i + 1] == y[i + 8] == 0
                        for i in [0, 2, 4, 6]
                    )
                )
            G = [
                [sum(x[i] * y[j] for x, y in lift) for j in range(16)]
                for i in range(16)
            ]
            self.assertEqual(rank(G), 4)
            for a, F, p, step in [
                (U, [list(c) for c in zip(*G, strict=True)], [0, 2, 4, 6], 6),
                (V, G, [0, 1, 8, 9], 9),
            ]:
                for v, i in zip(a, p, strict=True):
                    w = F[i].copy()
                    for q in [0, 1, 8, 9] if step == 6 else [0, 2, 4, 6]:
                        w[q + step] -= w[q]
                        w[q] = 0
                    self.assertEqual(w, v)
            if s % 2:
                for k, sign in enumerate([-1, 1]):
                    old = d["projections"][s - 1][k]
                    for i in [0, 2]:
                        self.assertEqual(
                            d["projections"][s][k][i], [sign * x for x in old[i + 1]]
                        )
                        self.assertEqual(
                            d["projections"][s][k][i + 1], [-sign * x for x in old[i]]
                        )
        for k in (0, 1):
            self.assertEqual(rank([r for b in d["projections"] for r in b[k]]), 6)


class Limits(unittest.TestCase):
    def test_histogram_and_embeddings(self):
        D = past(60, "calibrationsembeddings")
        sizes = Counter()
        for cap, n, mode, size, _ in D["masks"]:
            self.assertEqual(mode == 0, n == cap)
            sizes[cap, n] += size
        expected = Counter()
        for cap, steps, size, _ in past(60, "calibrationssupport")["levels"]:
            expected[cap, steps[-1]] += size
        self.assertEqual(expected, sizes)
        self.assertEqual(sum(v for (c, n), v in sizes.items() if c != n), 172)
        self.assertEqual(sum(r[3] for r in D["masks"] if r[2] == 1), 1)
        self.assertEqual(
            [r[:4] for r in D["highlights"]],
            [[3, 64, 7, 0], [32, 96, 14, 1], [96, 96, 15, 0]],
        )
        # Split over a prime independently of all integer signature computations.
        roots = [i for i in range(101) if (i * i - i - 1) % 101 == 0]
        M = [
            [
                prod(r for j, r in enumerate(z) if i >> (3 - j) & 1) % 101
                for i in range(16)
            ]
            for z in product(roots, repeat=4)
        ]
        O = operator()

        def evals(w):
            return [sum(x * y for x, y in zip(w, v, strict=True)) % 101 for v in M]

        cache = {w: evals(w) for w in set(O.values()) if any(w)}
        choices = [
            (1 << i | 1 << j, 1 << k | 1 << l, cache[w])
            for (i, j, k, l), w in O.items()
            if any(w)
        ]
        subsets = past(60, "calibrationstwists")["masks"]
        self.assertEqual(len(subsets), 172)
        for x, y, n, s, C, L, D in subsets:
            V = [w for a, b, w in choices if a & x == a and b & y == b]
            diag = [(a + b * roots[0]) % 101 for a, b in D]
            self.assertIn(diag, V)
            self.assertNotIn(0, diag)
            self.assertEqual(len(C), n)
            active = [j for j in range(16) if j & s == j]
            self.assertEqual(sorted(i for cls in C for i in cls), active)
            for cls in C:
                for j in cls[1:]:
                    self.assertTrue(
                        all(
                            (w[cls[0]] * diag[j] - w[j] * diag[cls[0]]) % 101 == 0
                            for w in V
                        )
                    )
            if 1 < n < 7:
                self.assertIn(1, map(len, C))
                self.assertTrue(
                    any(i in (1, 2, 4, 8) and (b or v and not v[0]) for i, d, v, b in L)
                )
            if n == 11:
                self.assertEqual((x, y), (36, 32))
                self.assertEqual(
                    [c for c in C if len(c) > 1],
                    [[0, 15], [1, 7], [2, 4], [8, 14], [11, 13]],
                )
                t = roots[0]
                self.assertEqual((5 * diag[7] - (8 - t) * diag[1]) % 101, 0)
                self.assertEqual((diag[4] - (t - 1) * diag[2]) % 101, 0)
            for i, d, v, b in L:
                self.assertEqual(d, D[i])
                if v:
                    tau, k = v
                    ratio = diag[i] * pow(roots[0], -k, 101)
                    other = diag[s ^ i] * pow(roots[1], -k, 101)
                    self.assertEqual((ratio - (-1) ** tau * other) % 101, 0)
                if b:
                    self.assertTrue(i in C[0] and d[0] % 5 == d[1] % 5 == 0)

    def test_pairing(self):
        data = past(60, "calibrationstwists")
        self.assertEqual(
            data["mod4"], [[0, 0, 0, 0], [0, 1, 45, 45], [1, 0, 0, 0], [1, 1, 45, 45]]
        )
        for i, j, k, l in product(range(2), repeat=4):
            self.assertEqual(
                sum(c * a[i] * b[j] * d[k] * e[l] for c, a, b, d, e in data["two"]),
                [[-5, 5, 0], [5, 15, 20], [0, 20, 20]][i + j][k + l],
            )
        # The four ternary powers after the odd-length unit twist.
        for A, B in [(2, 5), (0, 2)]:
            self.assertEqual(
                [
                    (-B if j == 0 else A + B if j == 3 else 0)
                    + A // 2
                    + B
                    + (-1) ** j * (A // 2)
                    for j in range(4)
                ],
                [A, B, A + B, A + 2 * B],
            )
        for h, p, q, r in [
            (1, 2, 0, 1),
            (1, 0, 1, 0),
            (1, 3, 1, -2),
            (2, 1, 2, 1),
            (3, 4, 2, 1),
        ]:
            self.assertEqual((h + q) * (h + p - q), (p + r) * (p + q - r))
        self.assertEqual(max(1 + p - p * p for p in range(-5, 6)), 1)

    def test_long_branches_on_physical_rows(self):
        witnesses = past(60, "calibrationsmoving")
        self.assertEqual(len(witnesses), 48)
        roots = [i for i in range(101) if (i * i - i - 1) % 101 == 0]
        M = [
            [
                prod(r for j, r in enumerate(z) if i >> (3 - j) & 1) % 101
                for i in range(16)
            ]
            for z in product(roots, repeat=4)
        ]
        O = operator()

        def evals(w):
            return [sum(x * y for x, y in zip(w, v, strict=True)) % 101 for v in M]

        def split(a, b, s):
            return (
                (b - a * roots[1 - s]) * pow(roots[s] - roots[1 - s], -1, 101)
            ) % 101

        for x, y, m, content, K, terms in witnesses:
            self.assertEqual(K["0"][1], 1)
            if (x, y) == (36, 32) and m % 2 == 0:
                self.assertEqual(len(terms), 3)
                self.assertEqual(content[-1], 1)
                if m == 12:
                    self.assertEqual(content, [1])
                    # The older coordinate readings use j=-1.
                    a, b = 1, 0
                    for _ in range(m):
                        a, b = 3 * a + 2 * b, 2 * a + 5 * b
                    self.assertEqual(gcd(2 * 5 ** (m // 2) - a, b), 3)
                if m == 24:
                    self.assertEqual(content, [3, 3, 7, 63, 9, 1])
            else:
                self.assertEqual(len(terms), 4)
            coeff = [
                sum(
                    prod(split(a, b, t) for (a, b), t in zip(row, s, strict=True))
                    for row in terms
                )
                % 101
                for s in product(range(2), repeat=4)
            ]
            i = (x & -x).bit_length() - 1
            j = (y & -y).bit_length() - 1
            diag = evals(O[i, i, j, j])
            for row in filtered(x, y):
                z = evals(row)
                for u, v in [(z, z), (diag, z)]:
                    result = sum(
                        c * pow(a, m - 1, 101) * b
                        for c, a, b in zip(coeff, u, v, strict=True)
                    )
                    self.assertEqual(result % 101, v[0] * pow(u[0], m - 1, 101) % 101)

    def test_short_tensors(self):
        D = past(60, "calibrationsearly")
        self.assertEqual(
            [[n, len(v), sum(z[2] for z in v)] for n, v in D[0]["mod4"]],
            [[3, 28, 448], [4, 9, 80], [5, 3, 8]],
        )
        for panel in D:
            x, y = panel["masks"]
            R = filtered(x, y) - {(0,) * 16}
            roots = [i for i in range(101) if (i * i - i - 1) % 101 == 0]
            vals = [
                [
                    prod(r for j, r in enumerate(z) if i >> (3 - j) & 1) % 101
                    for i in range(16)
                ]
                for z in product(roots, repeat=4)
            ]
            W = [
                [sum(u * v for u, v in zip(w, r, strict=True)) % 101 for r in vals]
                for w in R
            ]

            def verify(n, h, terms, vals=vals, W=W, roots=roots):
                table = [
                    sum(prod(r[i] for r, i in zip(f, bits, strict=True)) for f in terms)
                    % 101
                    for bits in product(range(2), repeat=4)
                ]
                self.assertEqual(rank([*vals]), 16)
                for seq in product(W, repeat=n):
                    w = [prod(t) % 101 for t in zip(*seq, strict=True)]
                    # Recover the coefficient tensor by four inverse binary evaluations.
                    for bit in (1, 2, 4, 8):
                        for i in range(16):
                            if not i & bit:
                                slope = (
                                    (w[i + bit] - w[i])
                                    * pow(roots[1] - roots[0], -1, 101)
                                    % 101
                                )
                                w[i + bit] = slope
                                w[i] = (w[i] - roots[0] * slope) % 101
                    target = prod(t[0] for t in seq) * h
                    self.assertEqual(
                        (sum(a * b for a, b in zip(w, table, strict=True)) - target)
                        % 101,
                        0,
                    )

            for n, h, F in panel["witnesses"]:
                verify(n, h, F)
            for n, G in panel["corners"]:
                verify(
                    n,
                    1,
                    [[[a * pow(d, -1, 101) % 101 for a in v] for v, d in z] for z in G],
                )
        self.assertEqual(
            [r[2] for r in D[0]["prices"] if r[0] < r[1] and r[2] < 7], [5, 6]
        )
        self.assertEqual([r[-1] for r in D[1]["prices"] if r[0] == r[1]], [2, 3, 3, 3])
