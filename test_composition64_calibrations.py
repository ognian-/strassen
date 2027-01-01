"""Independent short certificates and new controls for the LXIV calibration comparisons."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, product
from math import gcd, prod
from unittest import TestCase

from composition.fiftyfour._reserve import TABLE, P
from composition.fiftysix.sparebits import det
from composition.sixtyone.calibrations import old
from composition.sixtyone.calibrationsorbit import PAIRS, columns
from composition.sixtyone.displaced49 import S
from composition.sixtytwo.displacedcost import old_data


def data(name):
    return old(64, "calibrations" + name)


class Labels(TestCase):
    def test_calendar(self):
        D = data("motion")
        rows, masks = D["flags"]

        def dates(x, y):
            return 2**y - 2 ** (x - 1)

        self.assertEqual(masks, [dates(13, 29)])
        for _, k, end, (_, value, M) in rows:
            self.assertGreater(value, 0)
            if end in [2242, 1884]:
                expected = masks
            elif k:
                expected = [
                    dates(16, 29) + dates(14, 14),
                    dates(15, 29) + dates(13, 13),
                ]
            else:
                expected = [dates(15, 29)]
            self.assertEqual(M, expected)
        for e, (fixed, adaptive) in D["clock"]:
            self.assertEqual(adaptive, 135 * (e + 1) + e)
            self.assertEqual(fixed, adaptive + sum(range(e)))
        for e, l in product(range(3), repeat=2):
            # Two homogeneous histories give a common transcript iff
            # their residual Hamming balls meet on the surviving coordinates.
            for n in (2 * e + l, 2 * e + l + 1):
                both = any(
                    sum(t) <= e and n - l - sum(t) <= e
                    for t in product(range(2), repeat=n - l)
                )
                self.assertEqual(both, n == 2 * e + l)

    def test_budget(self):
        A, B = data("motion")["jets"]
        _, states, fixed, first, binary = A
        self.assertEqual((len(states), len(fixed), len(binary)), (24, 15, 567))
        self.assertEqual(
            [p[0] for p, v in fixed if all(v)],
            [[[0], [1], [2], [3]], [[0, 1], [2], [3]]],
        )
        self.assertTrue(all(not any(v) for p, v in first))
        h = Counter(tuple(map(bool, v)) for _, v in binary)
        self.assertEqual(len(h), 2)
        self.assertEqual(h[(False,) * 24], 546)
        self.assertEqual(max(map(sum, h)), 16)
        self.assertEqual(
            [p[0] for p, v in B[2] if len(p[0]) == 2 and all(v)],
            [[[0, 1, 2], [3]], [[0, 1], [2, 3]]],
        )
        self.assertEqual({sum(map(bool, v)) for _, v in B[3]}, {14})

    def test_rows(self):
        for start, certificates, bids, recipes in data("rows"):
            self.assertEqual(len(recipes), 85)
            self.assertEqual([360] * 3, [n for _, n in bids])
            names = bids[-1][0]
            self.assertEqual(len(names), 7)
            for d, a, b, skip in recipes:
                self.assertTrue(a != b and a in names and b in names)
                V = [s for j, s in enumerate(start) if j not in d]
                for r, z in zip((a, b), skip, strict=True):
                    self.assertIn(z, V)
                    for T in TABLE["systems"]:
                        self.assertTrue(det([T[i] for i in V if i != z] + [T[r]]))
            T = TABLE["systems"][1]
            for kit, blocks in certificates:
                self.assertEqual(len(blocks), 3)
                U = set()
                for d, pool in blocks:
                    V = [T[s] for j, s in enumerate(start) if j not in d]
                    self.assertFalse(det(V))
                    ext = [
                        s
                        for s, p in enumerate(P)
                        if p <= 3613
                        and s not in start
                        and any(det([*V[:j], T[s], *V[j + 1 :]]) for j in range(8))
                    ]
                    self.assertEqual(len(set(kit) & set(ext)), 1)
                    self.assertEqual(set(ext) - set(kit), set(pool))
                    self.assertTrue(U.isdisjoint(pool))
                    U.update(pool)

    def test_star_attachments(self):
        total = 0
        for pairs in combinations(PAIRS, 4):
            C = columns(pairs)
            if C:
                total += 1
                supports = [
                    tuple(i for i, x in enumerate(v) if x) for v in zip(*C, strict=True)
                ]
                small = [k for k in supports if len(k) == 2]
                self.assertEqual(len(small), len(set(small)))
                self.assertGreaterEqual(min(map(len, supports)), 2)
        self.assertEqual(total, 180)
        late = old(63, "calibrationsreader")
        self.assertIn("3019", str(late))

    def test_installed_factors(self):
        cases = [
            (1, ((0, 0), (1, 0)), ((1, 0), (1, 0))),
            (2, ((0, 1), (0, 0)), ((1, -1), (0, 0))),
            (5, ((-1, -1), (1, 1)), ((1, 0), (0, 0))),
        ]
        rows = []
        for j, C, H in cases:
            a, b = S[j]
            for x, u, v, y in product(range(2), repeat=4):
                self.assertEqual(
                    a.get(2 * x + u, 0) * b.get(2 * v + y, 0), C[x][y] * H[u][v]
                )
            rows.append([H[0][0] - H[1][1], H[0][1], H[1][0]])
        self.assertTrue(det(rows))
        bills = []
        for i in range(6):
            _, _, R = old_data(i)
            keep = [
                k
                for k in range(10)
                if not (i in (3, 4) and k in (5, 6, 9) or i == 5 and k in (5, 6))
            ]
            z = sum(max(abs(r[k]) for r in R) for k in keep)
            bills.append(
                z * (11 if i == 5 else 14) - 4 * max(sum(map(abs, r)) for r in R)
            )
        self.assertEqual(bills, [122, 136, 136, 392, 392, 120])

    def test_rank_one_exception(self):
        # Distinct signed nodes on the two non-K factors. Evaluate the exceptional
        # inverse parameter explicitly, also for unequal factor ranks.
        for r, s in product(range(1, 5), repeat=2):
            t = list(range(1, r + s + 2))
            w = [Q(1, prod(u - v for v in t if u != v)) for u in t]

            def moment(j, w=w, t=t):
                return sum(c * Q(u) ** j for c, u in zip(w, t, strict=True))

            self.assertNotEqual(moment(-1), 0)
            self.assertTrue(all(moment(j) == 0 for j in range(r + s)))
            K = [[moment(a + b - 1) for a in range(r)] for b in range(s)]
            self.assertEqual(sum(bool(x) for z in K for x in z), 1)

    def test_charge(self):
        T = data("stock")["fronts"]
        self.assertEqual(
            [len(d) for d in T], [26, 39, 36, 41, 49, 49, 49, 51, 57, 59, 57, 62]
        )
        knots = {Q(0), Q(2)}
        for j, H in enumerate(T, 1):
            xs = [Q(c - b, z - y) for (b, z, _), (c, y, _) in pairwise(H)]
            self.assertEqual(xs, sorted(set(xs)))
            self.assertTrue(0 < xs[0] < xs[-1] < 2)
            self.assertTrue(all(len(set(p)) <= j and len(p) == 12 for _, _, p in H))
            knots.update(xs)
        lo = Q(6, 13)
        hole = Q(22, 19)
        self.assertTrue({lo, hole} <= knots)

        def fee(x):
            d = x.denominator
            F = [min(b * d + x.numerator * z for b, z, _ in H) for H in T]
            a = min(Q(F[i] - F[4], (4 - i) * d) for i in range(4))
            b = max([Q(0)] + [Q(F[4] - F[i], (i - 4) * d) for i in range(5, 12)])
            return a, b, F[3] + F[5] - 2 * F[4]

        self.assertEqual(fee(lo), (Q(940, 13), Q(940, 13), 0))
        self.assertEqual(fee(hole), (Q(1336, 19), Q(1336, 19), 0))
        self.assertEqual(fee(Q(2)), (64, 56, 8))
        X = sorted(knots)
        for x, y in pairwise(X):
            a, b, z = fee(x)
            self.assertEqual(a > b, x > lo and x != hole)
            # To the left the 4/6 pair alone suffices if its second difference
            # never becomes positive. To the right use convexity of strict feasibility.
            if x < lo:
                self.assertLessEqual(z, 0)
            u, v, _ = fee((x + y) / 2)
            self.assertEqual(u > v, x >= lo)
        opts = [
            [w for c, z, w in H if c + z * hole == min(a + b * hole for a, b, _ in H)]
            for H in T[3:6]
        ]
        self.assertEqual(sorted(len(o) for o in opts), [1, 1, 2])
        A, B = opts[0][0], opts[2][0]
        self.assertEqual([i for i in range(12) if A[i] != B[i]], [0, 1, 2, 11])
        self.assertEqual(
            [sum(X[i] != A[i] for i in range(12)) for X in opts[1]], [1, 3]
        )

    def test_fifth_and_eleventh(self):
        # Isolate the Y^4 coefficient in the scaled fifth equation by
        # interpolation. Compute rho from the separate transverse tenth.
        def example(value):
            n, a, k, S0, u, lam = map(Q, (7, 2, 3, -4, -1, 5))
            L = lam * k**3
            J0 = 2 * lam * a * n**3
            transverse = 4 * S0 * u**8 * value - 8 * a * u**6 * n * S0
            rho = (transverse + 8 * a * u**6 * n * S0) / (4 * S0 * u**8)
            self.assertEqual(value, rho)

            def residual(Y, j1, V=value):
                B = n + S0 * Y
                E = Y * B / k
                w = a * Y**3 / L
                lhs = (
                    (L * Y - Y**4) / a * (B / k) ** 4
                    + (2 - 4 * V * Y / k) * E**3
                    + 2 * E**4 / a
                )
                rhs = (
                    E * (lam * n**3 + 3 * lam * k * S0 * n * E) / a
                    - w * V * Y * lam * n**3 / (k * a)
                    + w * (J0 + j1 * E) / a**2
                )
                return lhs - rhs

            j1 = (
                lam * n**3
                + lam**2 * k**3 * S0**3
                + 6 * lam * k * a * n * S0
                - 3 * a * lam * rho * n**2
            )

            # Interpolate an even polynomial in Y^2 of degree four.
            def contact(f):
                R = [(f(Q(i)) + f(-Q(i))) / 2 for i in range(5)]
                for order in range(1, 5):
                    R = [
                        (v - u) / ((i + order) ** 2 - i * i)
                        for i, (u, v) in enumerate(pairwise(R))
                    ]
                    if order == 2:
                        C = R[0]
                    if order == 3:
                        C -= 5 * R[0]
                    if order == 4:
                        C += 49 * R[0]
                return C

            self.assertFalse(contact(lambda y: residual(y, j1)))
            self.assertTrue(contact(lambda y: residual(y, j1 + 1)))
            self.assertTrue(contact(lambda y: residual(y, j1, value + 1)))

        for value in (0, -3, 5):
            example(value)
        for sign, t in product((-1, 1), (Q(4, 3), Q(-2))):
            L, g3, g4 = 3, 7, -4
            b = sign + L / t**3
            G = 16 * L * t + g3 * t**3 + g4 * t**4
            N = 16 * sign * L * t - (sign * t**3 + L) * (g3 + g4 * t)
            self.assertEqual(16 * (b * b - 1) * t**4, b * G + N)

    def test_pentagons(self):
        W = data("orders")
        words = W["matrices"]
        expected = {
            (
                m,
                "".join(
                    w[(j + 2 * a * i + t) % 5] for i, j in product(range(5), repeat=2)
                ),
            )
            for m, w in enumerate(("ABACC", "BCACB"), 1)
            for t, a in product(range(5), (-1, 1))
        }
        self.assertEqual(set(map(tuple, words)), expected)
        sets = []
        for axis in (5, 1):
            sets.append(
                [{j for j in range(25) if j // axis % 5 == h} for h in range(5)]
            )
        losses = [[set()], [{j} for j in range(25)], [*sets[0], *sets[1]]]
        for full, L, K, d, T in W["bills"]:
            self.assertEqual(len(K), ((3, 4, 5), (4, 5, 5))[full][L])
            self.assertEqual(d, 3 + int(L > 0))
            for erase in losses[L]:
                seen = {}
                for j, (family, word) in enumerate(words):
                    readings = tuple(word[i] for i in K if i not in erase)
                    target = j if full else family - 1
                    self.assertEqual(seen.setdefault(readings, target), target)
                    leaf = T
                    for _ in range(d):
                        if len(leaf) == 1:
                            break
                        q = leaf[0]
                        leaf = leaf[4 if q in erase else 1 + "ABC".index(word[q])]
                    self.assertEqual(leaf, [target])
            # Independent lower check: enumerate smaller translated panels.
            for K0 in combinations(range(1, 25), len(K) - 2):
                U = (0, *K0)
                bad = False
                for E0 in losses[L]:
                    seen = set()
                    if full:
                        seen = {tuple(w[i] for i in U if i not in E0) for _, w in words}
                        bad = len(seen) < 20
                    else:
                        a, b = (
                            {
                                tuple(w[i] for i in U if i not in E0)
                                for m, w in words
                                if m == q
                            }
                            for q in (1, 2)
                        )
                        bad = bool(a & b)
                    if bad:
                        break
                self.assertTrue(bad)
        for t in range(25):
            a, b = ({w[t] for m, w in words if m == q and w[0] == "C"} for q in (1, 2))
            self.assertTrue(a & b)

    def test_golden_arithmetic(self):
        W = data("orders")["example"]
        C = W["C"]
        X = W["factors"]
        self.assertEqual(
            gcd(*(c - C[1] * (0, 1, 1, 2, 3)[i.bit_count()] for i, c in enumerate(C))),
            1,
        )
        for i, k in enumerate(product((0, 1), repeat=4)):
            f = sum(prod(a[j] for a, j in zip(Z, k, strict=True)) for Z in X)
            self.assertEqual(f, (1, -1, 0, -1, -1)[sum(k)] + 9 * C[i])
            self.assertEqual(C[i] % 18, int(i == 0))
        # The four incidence directions and the last two independent rows
        # in weight two have determinant 2 on the six edge coordinates.
        edges = list(combinations(range(4), 2))
        A = [[int(i in e) for e in edges] for i in range(4)]
        A.extend([[int((1, j) == e) for e in edges] for j in (2, 3)])
        self.assertEqual(abs(det(A)), 2)
        R = {
            sum(
                1 << j
                for j, w in enumerate(product((1, 2), repeat=4))
                if all(a & b for a, b in zip(w, v, strict=True))
            )
            for v in product(range(1, 4), repeat=4)
        } | {0}
        pair = {i ^ j for i in R for j in R}
        for v in (0, 1):
            for m in (32489, 32489 ^ 38782):
                self.assertTrue(all((m ^ v ^ x) not in pair for x in pair))

    def test_loan_dates(self):
        logs = data("phase")
        self.assertEqual(Counter(t[1] for t in logs), Counter({13: 312, 61: 5, 62: 5}))
        counts = Counter()
        for i, h, n, C, R in logs:
            for flags, num in C:
                counts[tuple(flags)] += num
            self.assertTrue(
                set(R).isdisjoint(
                    {"book_gap", "book_interior", "booking_gap", "booking_interior"}
                )
            )
            for p, _, _, V, A, B in R.values():
                self.assertEqual(sorted(V), V)
                self.assertEqual(len(V), len(A))
                for a, b in zip(A, B, strict=True):
                    self.assertEqual(
                        b, sum(1 << k for k in range(0, n, 3) if (a >> k) & 7)
                    )
                if i in (349, 726) and p == 20 * h - 1:
                    self.assertEqual(V, [1435 * h + 238] * (h - 1) + [1435 * h + 398])
                    self.assertFalse(A[0] & A[-1])
                    self.assertTrue(B[0] & B[-1])
                if i == 79 and p == 259:
                    self.assertEqual(V, [16117] * 12 + [16127])
        self.assertEqual(
            counts,
            Counter({(False, False): 14343, (True, True): 2663, (True, False): 12}),
        )

    def test_consumed_waivers(self):
        for label, T in data("loss").items():
            total, deep, adres, rootless = (
                (16100, 2, 504, 0) if label == "A" else (349489, 274, 39318, 11517)
            )
            self.assertEqual(sum(m for d, m, row in T["front"]), total)
            self.assertEqual(sum(m for d, m, row in T["front"] if not d), rootless)
            self.assertEqual(
                sum(m for d, m, row in T["front"] if d and d[2] < d[1]), deep
            )
            self.assertEqual(
                sum(m for d, m, row in T["front"] if d and d[2] < d[0]), adres
            )
            for d, _, row in T["front"]:
                word, p, names, depth, lengths, root, actions, bills, others = row
                self.assertEqual(len(word), 9 * p + 2)
                self.assertEqual(set(actions), {-1, *names})
                for a, (x, y, z) in zip(actions, bills, strict=True):
                    self.assertEqual(
                        x,
                        p
                        + max(
                            [w for j, w in zip(names, lengths, strict=True) if j != a]
                            or [0]
                        ),
                    )
                    self.assertLessEqual(x, y)
                    self.assertLessEqual(y, z)
                if d:
                    self.assertTrue(min(d) > 0 and d[1] <= d[0])
                    b = bills[actions.index(root)]
                    self.assertEqual([x - y for x, y in zip(others, b, strict=True)], d)
                    self.assertEqual(
                        [names[i] for i, t in enumerate(depth) if t == 1], [root]
                    )
                else:
                    self.assertEqual(root, -1)
            for (tag, x, y, z, meet), count, row in T["common"]:
                if meet:
                    continue
                names, bills = row[-3:-1]
                W = [
                    {i for i, f in zip(names, r, strict=True) if f == min(r)}
                    for r in zip(*bills, strict=True)
                ]
                self.assertEqual(
                    (x, y, z), tuple(bool(W[j] & W[(j + 1) % 3]) for j in range(3))
                )
                self.assertEqual(count, 3165 if z else 92)
                self.assertEqual(row[5], -1)

    def test_infinite_switches(self):
        Q0 = data("contracts")
        for a, b in zip(Q0["adaptive"], data("motion")["jets"], strict=True):
            self.assertEqual(len(a), len(b[1]))
            self.assertTrue(
                all(u & ~v == 0 for u, v in zip(a, b[2][0][1], strict=True))
            )
        self.assertEqual([sum(map(bool, t)) for t in Q0["adaptive"]], [16, 22])
        schedules = {
            349: (8, 21, 1, 1435, 238, 398),
            726: (8, 0, 0, 1435, 238, 398),
            79: (21, 21, 1, 1227, 166, 269),
            924: (16, 0, 0, 1820, 201, 389),
        }
        for i, upper, fail, h, rows in Q0["ceilings"]:
            h0, book, first, slope, a, b = schedules[i]
            self.assertEqual(h0, h)
            self.assertEqual(fail, [])
            self.assertEqual(len(rows), 117)
            self.assertEqual(len(upper), 2)
            for seat, q, F, E, D, I, J in rows:
                K = a if (seat, q) == (book, first) else b
                if K == a:
                    self.assertEqual(len(J), 2)
                for proof, U, price in ((I, E, K), (J, D, b)):
                    self.assertLessEqual(proof[0], h)
                    if len(proof) == 2:
                        self.assertTrue(all(t[proof[1]] >= 20 for t in F + U))
                        continue
                    u, v, x, y = map(Q, proof[1:])
                    self.assertGreaterEqual(min(u, v), 0)
                    for B, C in ((F, x), (U, y)):
                        self.assertEqual(
                            C, min(c + (p - 20) * u + (r - 20) * v for p, r, c in B)
                        )
                    self.assertGreaterEqual(y, slope)
                    self.assertGreaterEqual(x + (h - 1) * y + u + v, h * slope + price)
            for q, (f, e, rest) in upper:
                _, _, F, E, D, *_ = next(w for w in rows if w[:2] == [book, q])
                self.assertIn(f, F)
                if q == first:
                    self.assertIn(e, E)
                else:
                    self.assertEqual(e, [0, 0, 0])
                self.assertTrue(all(z in D for z in rest))
                self.assertIn([20, 20, slope], D)
                n = 1 + int(q == first) + len(rest)
                x, y, c = map(sum, zip(f, e, *rest, strict=True))
                self.assertLess(max(x, y), 20 * n)
                self.assertEqual(c, slope * n + (a if q == first else b))
