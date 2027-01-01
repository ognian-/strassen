"""Independent receipts and small controls for LXV's calibrations."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from functools import reduce
from itertools import combinations, product
from math import comb, prod
from operator import and_
from pathlib import Path

import sympy as sp

from composition.fiftynine.polar import S, phase


def old(k, name):
    return json.loads(
        (
            Path(__file__).parent / f"artifacts/campaign{k}/calibrations{name}.json"
        ).read_text()
    )


class TestCalibrations(unittest.TestCase):
    def test_interpretations(self):
        T = old(65, "motion")["jet"]
        ledger = T["ledger"]
        for index, key in enumerate(
            (
                lambda r: None,
                lambda r: r[0],
                lambda r: tuple(r[3]),
                lambda r: tuple(r[4]),
                lambda r: tuple(r[3]) + (-1,) + tuple(r[4]),
                lambda r: len(r[3]),
                lambda r: tuple(r[1:3]),
            )
        ):
            groups = {}
            for row in ledger:
                k = key(row)
                groups[k] = groups.get(k, 2**14 - 1) & row[-1]
            self.assertEqual(len(groups), [1, 2, 86, 62, 334, 3, 25][index])
            self.assertEqual(reduce(and_, groups.values()), 0)
            winners = [
                [i, j]
                for i, j in combinations(range(14), 2)
                if all(((1 << i) | (1 << j)) & g for g in groups.values())
            ]
            self.assertEqual(winners, T["views"][index][-1].get("lists", []))
        self.assertIn([[4, 23, 25, 38], 14], old(64, "motion")["jets"][0][1])
        self.assertIn([4, 14, 14, [23, 25, 38], [4], 1], ledger)
        self.assertEqual([sum(map(int.bit_count, y)) for y in T["first"]], [96, 76])
        self.assertEqual([sum(map(bool, y)) for y in T["first"]], [16, 22])

    def test_clock_calendar(self):
        T = old(65, "motion")
        for e, v in enumerate(T["clock"]):
            self.assertEqual(v, [135 * (e + 1), 135 * (e + 1) + 2 * e])
        C = T["calendar"]
        aim = 2**29 - 2**12
        self.assertEqual(C["menus"], [[aim, [aim], []]] * 3)
        for k, m, price, damage, date, L in C["scores"]:
            v = list(map(int, L))
            self.assertLess(damage, price)
            self.assertEqual([date], [i + 1 for i, x in enumerate(v) if x == max(v)])
            self.assertEqual(date, 16)
        signs = old(65, "loss")["signs"]
        good = [j for j in range(33) if min(v[j] for k, m, v in signs) > 0]
        self.assertEqual(good, list(range(1, 24)))

    def test_names(self):
        cases = old(65, "loss")["examples"]
        self.assertEqual(Counter(x[0] for x in cases), Counter("AACC"))
        for key, _, p, J, D, L, t, comp in cases:
            self.assertEqual(D[J.index(t)], 1)
            for i, (fee, records) in enumerate(comp, 1):
                self.assertEqual(len(records), sum(comb(4, r) for r in range(i + 1)))
                for W, (address, depth, hidden) in records:
                    self.assertLessEqual(len(W), i)
                    self.assertEqual(
                        address,
                        p + max(l for n, l in zip(J, L, strict=True) if n not in W),
                    )
                    self.assertLessEqual(address, depth)
                    self.assertLessEqual(depth, hidden)
                for j, q in enumerate(fee):
                    self.assertEqual(
                        q,
                        min(V[j] for W, V in records if t not in W)
                        - min(V[j] for W, V in records if t in W),
                    )
            f, g = comp[0][0], comp[1][0]
            self.assertEqual(f[0], g[0])
            self.assertLess(f[1], g[1])
            self.assertGreater(f[2], g[2])

    def test_lost_dispatch(self):
        cases = old(65, "rows")
        self.assertEqual(len(cases), 8)
        for start, bills, rights, hist, union in cases:
            self.assertEqual([c for W, c in hist], [150, 50, 40, 120])
            self.assertEqual([c for c, _, _ in bills], [3377, 3611, 3612, 3613])
            for _, left, cert in bills:
                self.assertEqual(left, 0)
                self.assertEqual(cert, [[[4, 6], [6, 8 if 7 in start else 7, 19, 30]]])
                self.assertTrue(set(union).isdisjoint(cert[0][1]))
            self.assertTrue(all(set(W) <= set(rights) for W, c in hist))

    def test_paid_pairs(self):
        cases = old(65, "phase")
        self.assertEqual(
            sum(sum(n for counts, n in hist) for bank, h, hist, D in cases), 2228
        )
        for bank, h, hist, D in cases:
            self.assertFalse(any("gap" in k for k in D))
            self.assertEqual(len(set(D["total"][3])), 1)
            cap, lo, hi, bill, pairs, roots, books = D["target"]
            self.assertEqual((cap, lo, hi), (20 * h - 1, 1, h))
            for i, x in enumerate(pairs):
                live = [j for j in range(351) if x >> j & 1]
                self.assertEqual(
                    roots[i], sum(1 << j for j in {k // 3 * 3 for k in live})
                )
                self.assertEqual(
                    books[i], sum(1 << j for j in {k // 9 * 9 for k in live})
                )
                if i:
                    self.assertEqual(
                        live,
                        sorted(9 * (k // 9) + 3 * (k % 3) + (k // 3) % 3 for k in live),
                    )
            if h != 61:
                continue
            self.assertEqual(reduce(and_, pairs[1:]), 0)
            self.assertEqual(len(set(bill[1:-1])), 1)
            base, r, s = (21, 1, 0) if bank in (349, 79) else (0, 0, 2)
            self.assertTrue(reduce(and_, roots) >> (9 * base + 3 * r) & 1)
            self.assertTrue(reduce(and_, pairs[1:-1]) >> (9 * base + 4 * r) & 1)
            self.assertTrue(pairs[-1] >> (9 * base + 3 * r + s) & 1)
            self.assertEqual(D["root"][0], 1218)
            self.assertFalse(reduce(and_, D["root"][5]))
            self.assertTrue(reduce(and_, D["root"][6]))

    def test_fee_punctures(self):
        T = old(65, "stock")
        lines = T["fronts"]
        self.assertEqual(
            list(map(len, lines)), [34, 34, 41, 39, 39, 40, 40, 39, 48, 53, 54, 54]
        )

        def costs(p):
            return [min(c + z * (p - 4) for c, z, _ in V) for V in lines]

        for p, _, _, U, _ in old(63, "stock")[2:11]:
            self.assertEqual(costs(p), [b + p * z for b, z, _ in U])
        self.assertEqual(
            T["wins"], [["4", "22/5"], ["22/5", "383/70"], ["383/70", "48"]]
        )
        for p, fee in ((Q(22, 5), Q(324, 5)), (Q(383, 70), Q(111, 2)), (Q(48), Q(328))):
            a = costs(p)
            charged = [v + fee * (i + 1) for i, v in enumerate(a)]
            self.assertEqual(
                [i + 1 for i, v in enumerate(charged) if v == min(charged)], [4, 5, 6]
            )
            if p == 48:
                continue
            _, five, _ = [
                [plan for c, z, plan in lines[k] if c + (p - 4) * z == a[k]]
                for k in (3, 4, 5)
            ]
            self.assertEqual(len(five), 2)
            hit = []
            for plan in five:
                base = next(q for c, z, q in lines[3] if c + (p - 4) * z == a[3])
                hit.append({i for i in range(12) if plan[i] != base[i]})
            self.assertTrue(hit[0].isdisjoint(hit[1]))

    def test_exact_golden(self):
        terms, labels, count = old(65, "gold")["terms"]
        coords = {"a": [1, 0], "b": [0, 1], "p": [1, 1], "n": [1, -1]}

        def tensor(word, j):
            return prod(coords[w][j >> i & 1] for i, w in enumerate(word))

        simple = {
            sum(tensor(w, j) << j for j in range(16)) for w in product("abp", repeat=4)
        } | {0}
        pairs = {u ^ v for u in simple for v in simple}
        self.assertEqual(len(pairs), count)
        triples = {u ^ v for u in simple for v in pairs}
        for i, T in enumerate(terms):
            mask = 0
            for j in range(16):
                a, b = 1, 0
                for _ in range(j.bit_count()):
                    a, b = b, a + b
                v = [a, b, a - b][i]
                self.assertEqual(
                    sum(s * tensor(w, j) for s, w in T), v + [-1, 1, -1][i] * (j == 0)
                )
                mask |= (v % 2) << j
            self.assertEqual([mask, mask ^ 1], labels[2 * i : 2 * i + 2])
            self.assertTrue(all(mask ^ u not in triples for u in pairs))
            self.assertTrue(all(mask ^ 1 ^ u not in pairs for u in pairs))

    def test_erased_signs(self):
        hist, S0, V, edges, C = old(65, "gold")["marks"]
        self.assertEqual(sum(n for v, n in hist), comb(24, 3))
        self.assertEqual(hist[0], [256, 56])
        self.assertTrue(all(C[i] != C[j] for i, j in edges))

        def groups(k, axis, w):
            return tuple(w[s] for s in S0 if divmod(s, 5)[axis] != k)

        for k, axis in product(range(5), range(2)):
            answers = [groups(k, axis, w) for w in V]
            self.assertEqual(len(set(zip(answers, C, strict=True))), 20)
            self.assertEqual(len(set(answers)) == 20, k == 4)
        # One global loss across two physically independent copies.
        for k, axis in product(range(5), range(2)):
            self.assertEqual(
                len(
                    {
                        (groups(k, axis, w), groups(4, axis, v), C[i] ^ C[j])
                        for i, w in enumerate(V)
                        for j, v in enumerate(V)
                    }
                ),
                400,
            )
        for i, j in product(range(5), repeat=2):
            # A row and column translation stays within the 20 matrices.
            self.assertEqual(
                {
                    "".join(
                        w[5 * ((a + i) % 5) + (b + j) % 5]
                        for a, b in product(range(5), repeat=2)
                    )
                    for w in V
                },
                set(V),
            )

    def test_crossed_blocks(self):
        # Both left and right bases use actual installed local factors.
        def W(row, side):
            return sp.Matrix(
                [[phase(*S[row], 1 - t, t)[side][i] for t in (0, 1)] for i in range(4)]
            )

        a, b = sp.symbols("a b")
        for (u, v, r), f in [
            ((0, 1, 5), (1, 1)),
            ((0, 2, 5), (-1, 1)),
            ((5, 0, 2), (-Q(1, 2), Q(1, 2))),
        ]:
            X, Y = [
                sp.Matrix.hstack(W(u, d), W(v, d)).inv() * W(r, d) * sp.Matrix([a, b])
                for d in (0, 1)
            ]
            for j, i in enumerate((0, 2)):
                self.assertEqual(
                    sp.expand(X[i] * Y[i + 1] - Y[i] * X[i + 1]), f[j] * (a * a + b * b)
                )

    def test_last_free_pivot(self):
        # Every free word admits both values even after a nonlinear shift,
        # and two of any three proper cuts miss a common leaf.
        words = list(product(range(2), repeat=3))
        for x, y, z in words:
            for m in range(1, 8):
                self.assertEqual(
                    {(x * y + z + (m & j).bit_count()) % 2 for j in range(8)}, {0, 1}
                )
        proper = [
            {w for w in words if w[: len(p)] == p}
            for d in range(1, 4)
            for p in product(range(2), repeat=d)
        ]
        self.assertTrue(
            all(
                any(len(a | b) < 8 for a, b in combinations(T, 2))
                for T in combinations(proper, 3)
            )
        )
        for x, y in product(range(3), repeat=2):

            def send(t, v):
                return t - v + t * t + t * v + 2 * v * v

            self.assertEqual((send(x, y) - send(-x, -y)) % 3, (2 * x - 2 * y) % 3)

    def test_incompatible_denominators(self):
        # Possible exponent vectors of nW - kappa U at order j.
        # Negative degrees force the two sides to be individually zero.
        def exponents(d):
            if d < 0:
                return []
            return [w for w in product(range(d + 1), repeat=5) if sum(w) <= d]

        def shift(D, inc):
            return {
                tuple(u + v for u, v in zip(w, inc, strict=True)) for w in exponents(D)
            }

        # a, r, n, d, u. Allow any residual degree in the two free names.
        for j in range(1, 10):
            U = shift(4 - j, (-1, 0, -3, 0, 0))
            W = shift(2 - j, (-1, -2, 1, 0, 0))
            R = shift(9 - j, (0, 0, 0, -1, -8))
            self.assertTrue(U.isdisjoint(W))
            self.assertTrue(R.isdisjoint(U | W))

    def test_scaled_monomials(self):
        # j = drop in degree, i,k,m = exponents of a,x,wY.
        # Other direction variables can take up all residual degree.
        for h in (3, 4):
            q0, r0 = set(), set()
            for degree in (4, 10):
                for j in range(degree + 1):
                    for i, k, m in product(range(degree - j + 1), repeat=3):
                        if i + k + m + j > degree:
                            continue
                        # w=aY^h/W.  x has minimum Y degree 1 with
                        # coefficient n/kappa, hence no factor a.
                        wa = i + j + m
                        wy = k + m + h * (j + m)
                        if degree == 4:
                            if j + m == 0 or (j + m == 1 and not i):
                                continue
                            if h == 3 and j == 1 and m == k == 0:
                                continue
                            self.assertGreaterEqual(wa, 2)
                            self.assertGreaterEqual(wy, 4)
                            if wy == 4:
                                q0.add((j, k, m))
                        else:
                            # u^8(n^2+8 kappa d x) canceled first.
                            if j + m == 0 and (k < h or not i):
                                continue
                            self.assertGreaterEqual(wa, 1)
                            self.assertGreaterEqual(wy, h)
                            if wy == h:
                                r0.add((j, k, m))
            self.assertEqual(q0, {(1, 0, 0)} if h == 4 else {(1, 1, 0), (0, 0, 1)})
            self.assertEqual(r0, {(1, 0, 0), (0, h, 0)})
            for j in range(1, 81):
                p = j * h + h * h
                self.assertGreaterEqual(
                    2 * p - j, max(0, -2 * p + h * max(3, h, j - 1))
                )
        a, n, u, d, Y, Z, w, k = sp.symbols("a n u d Y Z w k")
        x = (Y * (n + 2 * d * Y) - w * Z) / k
        # Compare the required physical R exactly through the derivative.
        R = ((u**4 - a * w * u**2 + a * w**3) ** 2 - w**8) * (
            n + 4 * d * Y
        ) ** 2 + w**10
        rem = sp.expand(u**8 * (n * n + 8 * k * d * x) - R)
        self.assertEqual(rem.coeff(w, 0), 0)
        self.assertEqual(
            sp.expand(
                rem.coeff(w, 1) + 8 * d * u**8 * Z - 2 * a * u**6 * (n + 4 * d * Y) ** 2
            ),
            0,
        )

    def test_returned_sign(self):
        y, w, L, M, r, c, d = sp.symbols("y w L M r c d")
        for h, e in product((3, 4), (-1, 1)):
            if h == 3:
                G = 16 * r**2 * L * y + c * y**3 + d * y**4
                N = 16 * r**2 * e * L * y - (e * y**3 + L) * (c + d * y)
                ans = L + e * y**3
            else:
                G = 16 * r**2 * (L + M * y)
                N = e * G
                ans = L + M * y + e * y**4
            H = sp.expand(
                -16 * r**2 * (w**2 - y ** (2 * h))
                + w * G / y ** (4 - h)
                + y ** (2 * h - 4) * N
            )
            self.assertEqual(sp.expand(H.subs(w, ans)), 0)
            self.assertEqual(sp.diff(H, w).subs({y: 0, w: L}), -16 * r**2 * L)
            self.assertEqual(4 * h - 1, 11 if h == 3 else 15)


if __name__ == "__main__":
    unittest.main()
