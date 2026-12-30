"""Independent finite tests for Campaign LVIII purchase and repair laws."""

from collections import Counter
from itertools import combinations, groupby, pairwise, permutations, product
from math import gcd
from unittest import TestCase

import numpy as np
from gmpy2 import mpq as Q

from composition.fiftyeight import calibrations_rotate as rotate
from composition.fiftyeight.calibrations_algebra import supply
from composition.fiftyeight.calibrations_banks import price
from composition.fiftyeight.calibrations_classes import key
from composition.fiftyeight.calibrations_joint import charges, reduce_bill
from composition.fiftyeight.calibrations_jointclock import onset10, t
from composition.fiftyeight.calibrations_prefix import replay
from composition.fiftyeight.calibrations_stream import SCALE, charge
from composition.fiftyfour._reserve import TABLE
from composition.fiftysix.sparebits import allowed, det
from composition.fiftythree._fox import bank, dot, unpack
from composition.fortyseven.common import past


def new(k):
    return past(58, "calibrations_" + k)


def trees(a, b):
    if b == a + 1:
        yield [a]
    for j in range(a + 1, b):
        for x, y in product(trees(a, j), trees(j, b)):
            yield [j, x, y]


class Calibrations(TestCase):
    def test_stream(self):
        for u, v, e, k in [(2, 3, 1, 1), (1, 3, 3, 0), (3, 3, 2, 2), (4, 1, 0, 0)]:
            n = u + v
            p = [Q(u, n), Q(v, n)]
            total = Q(0)
            for w in product(range(2), repeat=n):
                weight = p[w[0]]
                for i, j in pairwise(w):
                    weight *= p[j] / (1 << e) + (1 - Q(1, 1 << e)) * (i == j)
                length = n.bit_length() + k + 4
                for _, run in groupby(w):
                    length += k + 1 + ((len(list(run)) - 1) >> k)
                total += length * weight
            self.assertTrue(
                charge(u, v, e, k, 0) <= SCALE * total <= charge(u, v, e, k, 1)
            )
        self.assertEqual([x["first"] for x in new("stream")], [7, 7, 8])

    def test_backups(self):
        # Alternations mixed with long chains trigger terminal and
        # partial verification with both corrupt bits and invalid replies.
        for w in ["01" * 29 + "0" * 60, "0" * 33 + "1" + "0" * 61 + "10001", "0" * 115]:
            _, hist = replay(w, 6)
            self.assertEqual(hist[False, 0], hist[False, 1])
            self.assertGreater(hist[False, 1], 90)
        z = new("prefix")["withdrawals"]
        self.assertEqual([max(v[0] for v in group) for group in z.values()], [4, 3, 2])

    def test_overlapping(self):
        d = new("decoder")
        A = np.array(d["overlap"]["columns"]).T
        self.assertEqual(np.count_nonzero(A, axis=0).max(), 9)
        for k in range(10):
            available = [j for j in range(10) if j != k]
            values = {
                tuple(t @ A[list(I)])
                for m in (2, 3)
                for I in combinations(available, m)
                for t in (np.ones(m, dtype=int), -np.ones(m, dtype=int))
            }
            self.assertTrue(all(tuple(e) in values for e in np.eye(8, dtype=int)))
        W = d["survey"]["overlap"]
        score = max(
            sum(W[j][p[j]] for j in range(7)) + W[7][7] for p in permutations(range(7))
        )
        self.assertEqual(score, d["survey"]["preserved"])

    def test_gauge(self):
        for data in new("cells"):
            n = data["rows"]
            w = data["lists"][0][0]
            x = [u ^ 51 for u in w[:n]][::-1] + [v ^ 85 for v in w[n:]]
            self.assertEqual(key(n, w), key(n, x))
        for n, T in new("lifts"):
            self.assertEqual(len(T), 132 if n == 5 else 144)
        self.assertEqual(
            [z[0] for z in new("lifts")[1][1] if z[2] == "two steps"], [621, 666]
        )

    def test_charges(self):
        # Two-dimensional diagonal basis with joint entrants (1,1),(1,3).
        G = [1, 3, -3, 0]
        H = [1, 9, 0, -3]
        for i in range(4):
            E = charges(G, H, 3, 0, i)
            L = np.array([[3, 0], [0, 1], [1, 1], [1, 3]])
            b = np.delete(L, i, axis=0)
            index = gcd(
                *(int(u[0] * v[1] - v[0] * u[1]) for u, v in combinations(b, 2))
            )
            self.assertEqual(index == 1, E is not None)
            if E is None:
                continue
            V, K = E
            values = [int(j == i) - int(v) for j, v in enumerate(V)]
            r = reduce_bill(values, K)
            actual = min(
                (max(map(abs, t)), sum(map(abs, t)))
                for t in product(range(-6, 7), repeat=3)
                if np.array_equal(t @ b, L[i])
            )
            self.assertEqual(tuple(r[:2]), actual)

        def width(m):
            if m == 1:
                return 0
            return max(
                [1]
                + [
                    width(d) + width(m // d)
                    for d in range(2, m)
                    if not m % d and gcd(d, m // d) == 1
                ]
            )

        for panel, target in zip(
            new("joint"),
            [[78, 52, 4], [255, 144, 30, 2], [656, 647, 114, 14, 1]],
            strict=True,
        ):
            self.assertEqual(
                Counter(map(width, panel["indices"])), dict(enumerate(target))
            )
            self.assertEqual(
                sorted(Counter(panel["indices"]).items()),
                list(map(tuple, panel["counts"])),
            )

    def test_fox(self):
        f = new("fox")
        K, A, B = bank()
        w = list(map(int, f["point"]))
        D = max(abs(dot(u, w)) for u in K)
        v = Q(f["price"]) * D
        self.assertEqual(v, abs(dot(A[12], w)))
        self.assertEqual(v, Q(1001, 1000) * abs(dot(A[23], w)))
        self.assertEqual(v, abs(dot(K[11], w)))
        self.assertTrue(all(abs(dot(A[i], w)) <= v for i in unpack(B[0])))
        q = Q(2501, 10**5)
        a, b, x, y, r, s, h = map(Q, f["boundary"])
        self.assertEqual(q / b, x)
        self.assertEqual(q / h, y + (q / a - x) * (s - y) / (r - x))
        for group in new("poles").values():
            self.assertEqual(group["total"], sum(t[1] for t in group["plans"]))

    def test_banks_and_sign(self):
        laws = new("banks")["laws"][79]
        self.assertIn((41, 2361), price(laws, 2, 1))
        self.assertNotIn((41, 2361), price(laws, 2, 1, True))
        for row in new("jointclock")["joint"]:
            q = Q(row["new"][2])
            a = onset10()(q)
            self.assertEqual(t.val(t.adverse(None, a, 0, t.EPS), q), 0)
            self.assertLess(t.onset(q, t.EPS), a)
            self.assertLess(a, t.onset(q, 0))

    def test_leaf_prices(self):
        start = past(56, "sparebits")["banks"][0][0]
        case = new("spares")[0]
        self.assertEqual(len(case["palette"]), 5)
        for T, W, s in case["leaves"]:
            self.assertTrue(allowed(T))
            if len(W) > 1:
                for i in set(range(11)) - set(T):
                    keys = [start[j] for j in range(11) if j != i and j not in T] + [s]
                    for A in TABLE["systems"]:
                        self.assertTrue(det([A[k] for k in keys]))

    def test_priced_rotations(self):
        for q in (0, 1, 4):
            Z = rotate.kernel([7, 13, 11, 7, 20], q)
            L, R = rotate.weights(Z)
            paths = list(trees(0, len(Z)))
            for side, H in enumerate([L, R]):
                costs = []
                for T in paths:
                    actual = sum(
                        Z[i][j] * rotate.look(i, j, T)
                        for i, j in permutations(range(len(Z)), 2)
                        if (j > i) == side
                    )
                    costs.append(actual)
                    self.assertEqual(actual, rotate.charge(H, T, 0, len(Z)))
                self.assertEqual(min(costs), rotate.roots(H)[0])
        self.assertEqual(len(new("rotate")["runs"]), 48)

    def test_navigation(self):
        results = [a[-1][1:] for arms in new("rotate")["runs"] for a in arms]
        for rate, extra, expected in [
            (1, 0, [73, 94, 73]),
            (2, 0, [68, 140, 32]),
            (2, 1, [120, 0, 120]),
        ]:
            tally = Counter()
            for row in results:
                fees = [
                    bill + walk * (rate - 1 + extra * (i == 1))
                    for i, (_, walk, bill) in enumerate(row)
                ]
                self.assertEqual(fees.count(min(fees)), 1)
                tally[fees.index(min(fees))] += 1
            self.assertEqual([tally[i] for i in range(3)], expected)

    def test_three_positive_rotations(self):
        def rotate_child(tree, j, k):
            p, x, y = tree
            if p == j:
                self.assertEqual(y[0], k)
                return [k, [j, x, y[1]], y[2]]
            if p < j:
                return [p, x, rotate_child(y, j, k)]
            return [p, rotate_child(x, j, k), y]

        cases = [
            (0, 4, "110100110100101010100", ((3, 6), (7, 8))),
            (3, 0, "11110010011100001101100011001010100", ((8, 12), (14, 15))),
            (9, 0, "1111001010010011010011001100100", ((7, 10), (2, 3))),
        ]
        for n, q, s, ops in cases:
            H = rotate.address(n // 4)[n % 4]
            L, R = rotate.weights(rotate.kernel(H, q))
            tree = rotate.decode(s)
            self.assertEqual(rotate.charge(L, tree, 0, len(H)), rotate.roots(L)[0])
            for i, j in ops:
                tree = rotate_child(tree, i, j)
            self.assertEqual(rotate.charge(R, tree, 0, len(H)), rotate.roots(R)[0])

    def test_mixed(self):
        v = new("algebra")
        self.assertEqual(v["chart"]["compatible"], [[-1, -1], [1, 1]])
        flag = past(55, "coflags")["cubic"]["degree15"][34][0]
        a, m, _ = supply(flag)
        self.assertEqual((a, m), (0, ["u", "uuu"]))
        self.assertEqual(len(v["marks"]), 37)

    def test_jet(self):
        x = new("decisions")["dated"]
        self.assertEqual(sum(bool(case[0][1][0][0]) for case in x[:24]), 20)
        self.assertTrue(
            all(
                k[3] is None
                for case in x
                for cost in case
                for answer in cost
                for k in answer[1:]
            )
        )

    def test_tight_runs(self):
        # The lower bound allows every left or right edge as a test.
        def height(bits, n):
            if bits == 0:
                return -1
            if n == 1:
                return 0
            k = n // 2
            u, v = height(bits >> k, k), height(bits % (1 << k), k)
            return max(u, v) + (u == v)

        ranks = [height(i, 8) for i in range(256)]
        cylinders = [(x, x + n) for n in (1, 2, 4) for x in range(0, 8, n)]
        for k in (2, 3):
            n = 8 >> k
            for batch in combinations(cylinders, (1 << k) - 1):
                cells = Counter()
                words = []
                for i in range(8):
                    word = sum(1 << j for j, (x, y) in enumerate(batch) if x <= i < y)
                    cells[word] |= 1 << i
                    words.append(word)
                m = max(ranks[c] for c in cells.values())
                self.assertGreaterEqual(m, 3 - k)
                if m == 3 - k:
                    self.assertEqual(ranks[cells[0]], m)
                blocks = [set(words[i : i + n]) for i in range(0, 8, n)]
                self.assertTrue(
                    any(
                        len(q) == 1
                        and all((z ^ y).bit_count() <= 1 for z in q for y in r)
                        for i, q in enumerate(blocks)
                        for j, r in enumerate(blocks)
                        if i != j
                    )
                )

    def test_paid_suffixes(self):
        from composition.fiftyeight.calibrations_poles import census

        # Four independent parity arguments must all be observed.
        # Each of two registers reveals two of them in fixed order.
        # With a,b digits left, f(a,b)=f(a-1,b)^2+f(a,b-1)^2.
        bits = [sum(1 << j for j in range(16) if j & (1 << i)) for i in range(4)]
        T = [bits[:2] + [0] * 2, bits[2:] + [0] * 2]
        X = sum(1 << j for j in range(16) if j.bit_count() % 2)
        ans = census(T, X, 65535 ^ X, ())
        self.assertEqual(ans["total"], 50)
        self.assertEqual(ans["plans"][0][0], (137, 64, 0, 0, 0, 0, 4))
        for which, z in new("poles").items():
            self.assertEqual(z["total"], sum(row[1] for row in z["plans"]))
            self.assertEqual(z["old"], {"A": 6, "C": 3}[which])

    def test_graph_bounds(self):
        z = new("algebra")
        stats = Counter()
        exceptional = []
        for i, free, labels, base, plans in z["marks"]:
            cap = z["cost"] * (5 if 1 <= i <= 5 else 3) // 3
            if base <= cap:
                exceptional.append(i)
            for spec, rows in plans:
                for omit, lower, paid in rows:
                    self.assertLessEqual(lower, paid)
                    stats[len(spec), 0] += 1
                    stats[len(spec), 1] += lower <= cap
                    stats[len(spec), 2] += paid <= cap
                    if i == 34 and lower <= cap < paid:
                        self.assertEqual(
                            (spec, omit, lower, paid),
                            (["u", "uuu"], [9, 11], 7506432, 7786368),
                        )
        self.assertEqual(exceptional, [3, 4, 5])
        self.assertEqual(
            [stats[i, j] for i, j in product((1, 2), range(3))],
            [310, 160, 154, 940, 728, 705],
        )

    def test_thirteenth_order(self):
        # Polynomial restrictions after dividing by p, using exact values.
        for u, i, a, d in product([1, 2, 3], range(-2, 3), range(-2, 3), range(-2, 3)):
            j = d - i * u
            b = Q(3 * u * a + u * u * d, 2)
            v = 3 * a * a - b * b / (u * u) + 2 * i * u * b + j * (b + u * a)
            self.assertEqual(4 * v, (a + u * d) * (3 * a + u * d + 2 * i * u * u))
            w = a**3 + i * b * b + j * a * b
            if a + u * d == 0:
                self.assertEqual(w, 0)
            if 3 * a + u * d + 2 * i * u * u == 0:
                self.assertEqual(w, (a + i * u * u) ** 3)

    def test_policy_install(self):
        for kind, group in new("poles").items():
            records = group["plans"]
            self.assertEqual(group["total"], {"A": 16100, "C": 349489}[kind])
            shared = 0
            front = {}
            for (p, a, b, c, h, f, g), multiplicity, s in records:
                self.assertEqual(len(s), p)
                inline = h + (p - 2) // 9
                shared += multiplicity * (f + g < inline)
                fee = p + 1 + min(inline, f + g)
                front[fee] = max(front.get(fee, 0), Q(b, a))
            hits = []
            gain = 0
            for fee, r in sorted(front.items()):
                if r > gain:
                    hits.append(fee)
                    gain = r
            self.assertEqual(shared, {"A": 15903, "C": 226951}[kind])
            self.assertEqual(hits, {"A": [102, 110, 122, 141], "C": [103, 114]}[kind])
