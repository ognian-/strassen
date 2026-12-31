"""LX. Integral certificates and separate physical checks for the integer instruments."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from pathlib import Path

import numpy as np

from composition.fiftyseven import turnglue
from composition.fortyseven.common import past
from composition.sixty import instruments_books as books
from composition.sixty import instruments_clock as clock
from composition.sixty import instruments_freq as freq
from composition.sixty import instruments_lifts as lifts
from composition.sixty import instruments_prefix as prefix
from composition.sixty import instruments_sites as sites
from composition.sixty import instruments_turn as turns
from composition.sixty import instruments_waves as wave


def record(tag):
    return json.loads(
        (
            Path(__file__).parent
            / "artifacts"
            / "campaign60"
            / ("instruments_" + tag + ".json")
        ).read_text()
    )


class TestIntegerInstruments(unittest.TestCase):
    def test_grid_minimum(self):
        for r in range(-10, 11):
            a = np.array([r - 4 * 21])
            b = np.array([r + 3 * 21])
            for w in (-17_000_000, -2, 0, 3_000_000, 20_000_000):
                cost = min(
                    (1 << 23) * max(abs(z), abs(r) + int(r != 0)) + w * z
                    for z in range(a[0], b[0] + 1, 21)
                )
                self.assertEqual(
                    cost, lifts.terminal(a, b, np.array([r]), np.array([w]))
                )

    def test_verified_survivors(self):
        d = record("lifts")
        A, v = lifts.setup()
        costs = []
        for k, r in d["classes"].items():
            S, n = lifts.verify(A, int(k) * v, r["tree"])
            self.assertEqual(S, r["feasible"])
            self.assertEqual(n, r["visits"])
            self.assertLessEqual(len(S), 1)
            for u in S:
                z = abs(A @ u)
                costs.append((int(z.sum()), int(z.sum() + np.count_nonzero(z))))
        self.assertEqual(sorted(costs), [(665, 759), (680, 773)])
        self.assertEqual(min(d["mixed"]), 284)

    def test_slots(self):
        M = np.array([(0, 1), (1, 0), (0, 0), (2, 0), (1, 2), (0, 1)])
        d = np.array([2, 1])
        C = np.bincount(M @ np.array([3, 1]), minlength=9).reshape(3, 3)
        f, why = sites.chart(M, d, C, True)
        answer = min(
            sum(z)
            for z in product((False, True), repeat=len(M))
            if all(
                np.all(np.bincount(M[np.array(z), j], minlength=3)[:2] >= d)
                for j in range(2)
            )
        )
        self.assertEqual(f["use"], answer)
        self.assertEqual(np.count_nonzero(why), answer)
        for early, x in record("sites")["bands"].items():
            for day, row in x.items():
                self.assertEqual(
                    len(row["labels"]), row["conditions"][row["issue"]]["chart"]["use"]
                )
                for r, t, w1, w2, b in row["labels"][::117]:
                    self.assertTrue(0 <= r - int(early) < 256 and 1 <= b <= 3)
                    h = 4 * r // 7
                    for c, w in enumerate((w1, w2), 1):
                        z = 0
                        for i in range(14):
                            u = (2 * r - 1) ** 2 + t + c - 1 + i * h
                            for _ in range((h & -h).bit_length() - 1 + int(day)):
                                u = u // 2 if u % 2 == 0 else (3 * u + 1) // 2
                            z += (u % 2) << i
                        self.assertEqual(z, w)

    def test_laurent(self):
        p = 1543
        U = freq.geometry()
        for x, H in U.values():
            w = -pow(195, 129, p)
            for j in (1, 8, 117):
                z = pow(w, j, p)
                T = np.array(
                    [1, *[(pow(z, n, p) + pow(z, -n, p)) % p for n in range(1, len(H))]]
                )
                values = []
                for diagram in freq.ff.M:
                    v = 1
                    for a, b in diagram:
                        d = int(x[a] - x[b])
                        v = v * (pow(z, d, p) - pow(z, -d, p)) % p
                    values.append(v)
                self.assertEqual((T @ H % p).tolist(), values)
        J = freq.jets()
        self.assertEqual(J[:4, 3].tolist(), [2, 9, 6, 1])

    def test_paid_disclosures(self):
        d = record("freq")
        self.assertEqual(len(d["pair"]), 595)
        self.assertEqual(len(d["jet_exception"]), 4)
        self.assertEqual(sum(len(x[-1]) for x in d["split_exception"]), 8)
        prices = []
        for h in range(14, 29):
            row = d["tags"][str(h)]
            c = row["tag"]
            prices.append(len(set(c)))
            edge = {(i, j) for i, j, r in d["pair"] if r > h}
            self.assertTrue(all(c[i] != c[j] for i, j in edge))
            self.assertTrue(
                all(tuple(sorted(p)) in edge for p in combinations(row["clique"], 2))
            )
            self.assertEqual(len(row["clique"]), prices[-1] - int(h == 24))
        self.assertEqual(prices, [33, 33, 30, 29, 24, 20, 14, 12, 10, 9, 7, 5, 4, 3, 1])
        for r in record("spread"):
            self.assertEqual(len(set(r["plan"])), 30)
            self.assertEqual(sum(u % 2 == 0 for u in r["plan"]), 13)

    def test_midpoint(self):
        R = 657000000
        roots = np.array([[14.0, 129.0], [32561.0, 36200.0]])
        _, gain = wave.stable(R, 9, roots)
        from mpmath import mp

        with mp.workdps(55):
            for k, frequencies in enumerate(roots):
                for i, x in enumerate(gain[k]):
                    a = R + i + mp.mpf(".5")
                    exact = 0
                    for w in frequencies:
                        z = mp.mpc(".5", w)
                        exact += 2 * mp.re((a**z - (a + 1) ** z) / z)
                    self.assertLess(abs(float(exact) - x), 1e-16)

    def test_reversal(self):
        for row in record("waves"):
            for c in (1, 2):
                for name in ("prime", "odd", "cumulative"):
                    p = row["scores"]
                    k = f"{c}/{name}/"
                    for field in ("cross", "energy", "cost"):
                        u, v, z = [
                            np.array(p[k + s][field]) for s in ("anti", "even", "line")
                        ]
                        np.testing.assert_allclose(u + v, z, rtol=1e-8, atol=1e-14)
                    data = p[k + "cells"]
                    h = p[k + "anti"]["gain"]
                    np.testing.assert_allclose(
                        [r["gap"] for r in data],
                        [h[3], h[3] - h[4], h[3] - h[5]],
                        atol=1e-15,
                    )
                    for r in data:
                        self.assertTrue(r["span"][0] <= r["cross"] <= r["span"][1])
                        self.assertIn(r["tail"], range(1, 129))


class TestHistoricalInstruments(unittest.TestCase):
    def test_site_proofs(self):
        data = record("releases")
        self.assertEqual(
            [x[0] for x in data["remaining"]], past(59, "spiralseam")["remaining"]
        )
        self.assertEqual(data["outcomes"], {"missing": 179, "blocked": 43, "loop": 2})
        w = data["edits"]
        self.assertEqual(w["relaxed_moves"], 91)
        self.assertEqual(w["pair_only"], 49)
        self.assertEqual(
            sum(x[u] for x, u in zip(w["choices"], w["roles"], strict=True) if u >= 0),
            518,
        )
        _, G = turnglue.board()
        B, A = turnglue.windows(turnglue.certificates(), G)
        for why in data["outcomes"]:
            R, count, trace, _ = next(t for t in data["remaining"] if t[3][0] == why)
            free = turnglue.mask(R)
            V = set(turnglue.components(B, A[0] | A[1] | A[2] | A[3], free))
            hit = turnglue.neighbourhood(G)
            H = []
            for w in A:
                faces = [x for x in V if x & w & ~free]
                if len(faces) == 38 and all(
                    hit(i) & j for i, j in combinations(faces, 2)
                ):
                    H.append(w & ~free)
            self.assertEqual(len(H), count)
            for j, L, Q0 in trace:
                a, b = turnglue.mask(L), turnglue.mask(Q0)
                self.assertFalse(a & H[j])
                choices = {v for v in V if v & H[j] and not hit(v) & a}
                self.assertEqual(choices, {b} if b else set())
                if b:
                    V.remove(a)
                    V.remove(b)
                    V.add(a | b)

    def test_turn_law(self):
        for m, r in [(1, 7), (2, 4), (3, 3)]:
            p = {x: turns.probability(m, x) for x in product(range(m + 1), repeat=r)}
            self.assertEqual(sum(p.values()), comb(2 * m, m) ** r)
            marginal = Counter()
            for a, n in p.items():
                marginal[a[:-1]] += n
            for z, n in marginal.items():
                count = comb(2 * m, m)
                for b in z:
                    count *= comb(m, b) ** 2
                self.assertEqual(n, count)
        self.assertEqual(record("turn")["seam"]["linear_then_square"], ["0", "-1/27"])

    def test_deadlines(self):
        for k in (3, 4):
            for d in range(1, 14):
                for h in range(4):
                    a, b = prefix.scheme(k, d, h)
                    n = prefix.base(d) + h
                    words = list(zip(*a, *b, strict=True))
                    self.assertLessEqual(len(words[0]), n + prefix.suffix(k, d, h))
                    for i, j in combinations(range(2 * k), 2):
                        v, u = words[i], words[j]
                        q = len(a) if i // 2 != j // 2 else len(v)
                        self.assertGreaterEqual(sum(u[t] != v[t] for t in range(q)), d)

    def test_clean_phase(self):
        for n, d in ((13, 3), (15, 4), (17, 4), (23, 4), (25, 4)):
            f = clock.shifts(n, d)
            tests = clock.tests(n, d)
            self.assertTrue(clock.separates(n, [tests[x] for x in f]))
            trial = [
                j for j in range(n) if j not in {2 * d * k % n for k in range(n // 2)}
            ]
            self.assertEqual(clock.separates(n, [tests[i] for i in trial]), n == 15)
        self.assertEqual(
            [r["price"] for r in record("clock")["clock"]],
            [["457/64", "215/61"], ["29/4", "18/5"]],
        )

    def test_books(self):
        d = record("books")
        w = d["books"]
        group = {
            x: (i, j)
            for i, g in enumerate(past(56, "turnbooks")["disjoint"])
            for j, x in enumerate(g)
        }
        bank = [int(z, 16) for z in w["books"]]
        self.assertEqual(len(set(bank)), 185)
        for x, a, b in w["prefix"]:
            i, j = group[x]
            self.assertEqual(bank[a] >> i & 1, j)
            self.assertEqual(bank[a] ^ bank[b], (1 << 123) - 1 - (1 << i))
        for n in (3, 5, 7, 11, 101):
            self.assertEqual(len(books.books(n)), 4 if n == 3 else 2 + 3 * (n - 1) // 2)
        self.assertEqual(Q(d["pages"]["both"]["late"]), 13)
        self.assertEqual(
            d["pascal"]["free"]["first"][1] - d["pascal"]["free"]["late"][1], 44
        )


class TestReturnCalibration(unittest.TestCase):
    def test_from_displacements(self):
        from math import gcd

        from composition.sixty import instruments_return as ret

        roots = {}
        for a, b in ret.LAYERS:
            n = a * b
            units = np.array([i for i in range(n) if gcd(i, n) == 1])
            z = np.exp((2j * np.pi / n) * np.outer(np.arange(1, 129), units))
            roots[a, b] = z.sum(axis=1)
        for x, y in combinations(ret.LAYERS, 2):
            v = tuple((x + y).count(p) for p in ret.P)
            a = roots[x] * np.conj(roots[y])
            np.testing.assert_allclose(
                a, [ret.mark(v, j) for j in range(1, 129)], atol=2e-9
            )
        self.assertEqual(len(ret.CLASSES), 35)
        self.assertEqual(len(ret.probes()), 176)

    def test_cover(self):
        from composition.sixty import instruments_odd as odd

        evidence = record("odd")
        data, body = odd.proof()
        self.assertEqual(json.loads(json.dumps(data))["charges"], evidence["charges"])
        self.assertEqual(sum(data["critical_blocks"]), 202)
        # Independent unbounded multiset recurrence uses only the price of each question.
        dp = [[0] * 409 for _ in range(6)]
        dp[0][0] = 1
        for row in body.splitlines()[1:]:
            price = int(row.split()[0])
            for k in range(1, 6):
                for b in range(price, 409):
                    dp[k][b] += dp[k - 1][b - price]
        self.assertEqual([sum(q) for q in dp], [q[1] for q in evidence["totals"]])

    def test_reply_trees(self):
        data = record("return")
        for q in data["errors"]["prices"]:
            self.assertEqual(q["counts"][0][0], {9: 4, 2: 6, 3: 5}[len(q["times"])])
            lvs = {r for i, r in enumerate(q["levels"]) if q["minimal"][0] >> i & 1}
            for i, X in enumerate(data["classes"]):
                for fault in range(10):
                    tree = q["example"]
                    count = 0
                    for t in range(1, 10):
                        if isinstance(tree, int):
                            break
                        (j, r), yes, no = tree
                        if j == 30:
                            count += 1
                            self.assertIn(t, q["times"])
                            self.assertIn(r, lvs)
                        a = 1
                        for z, d in zip((2, 3, 5, 7, 11), X, strict=True):
                            if j % z == 0:
                                a *= (1 - z) ** d
                        tree = yes if ((a == r) != (t == fault)) else no
                    self.assertLessEqual(count, 1)
                    self.assertEqual(tree, i)


class TestAngularReversals(unittest.TestCase):
    def test_literal_joint_rows(self):
        from composition.lvii_pilot.gln import square
        from composition.sixty import instruments_angles as angles

        for r, m in (
            (15, 7),
            (15, 30),
            (30, 14),
            (60, 30),
            (90, 30),
            (45, 21),
            (28, 17),
        ):
            labels = [square.normal(r, t) for t in range(1 - r, r + 1)]
            eye = np.eye(2 * r)
            angular = np.array(
                [
                    sum(eye[i] for i, v in enumerate(labels) if v == item)
                    for item in sorted(set(labels))
                ]
            )
            paired = []
            first = []
            for side in range(2):
                for residue in range(m):
                    a = eye[r * side + residue : r * (side + 1) : m]
                    paired.extend(a + a[::-1])
                    if side == 0:
                        first.append(np.arange(len(a)) @ a)
            G = np.vstack((angular, paired))
            p = [(x + r, y) for x, y in square.partners(r)]
            self.assertEqual(
                2 * r - np.linalg.matrix_rank(G), len(angles.criterion(p, r, m))
            )
            self.assertEqual(np.linalg.matrix_rank(np.vstack((G, first))), 2 * r)

    def test_calendar_chains(self):
        from composition.sixty import instruments_angles as angles

        a = record("angles")
        self.assertEqual(a["costs"], [[1, 30], [2, 1736], [3, 1], [4, 3]])
        for r, p, c in a["hard"]:
            b = angles.chain(p, r, 30)
            self.assertEqual(b["amplification"], c["amplification"])
        for k in (61, 67, 71, 73):
            u, v = a["centres"][str(k)]["gram"]
            self.assertGreater(Q(u[0]) * Q(v[1]) - Q(u[1]) * Q(v[0]), 0)


class TestAngularMargins(unittest.TestCase):
    def test_grid(self):
        from mpmath import mp

        from composition.sixty import instruments_margin

        C = instruments_margin.grid()
        self.assertEqual(len(C), 514)
        with mp.workdps(55):
            for j, c in enumerate(C):
                self.assertLess(abs(2**56 * mp.cos(mp.pi * j / 257) - int(c)), 2)
        d = record("margin")
        self.assertEqual(d["plan"], record("spread")[1]["plan"])
        self.assertEqual(d["largest"], 45)
        self.assertEqual(sum(m for e, m in d["exponents"]), 595)


class TestInterventionStock(unittest.TestCase):
    def test_paid_tree(self):
        from composition.sixty import instruments_payment as paid

        q = record("payment")
        self.assertEqual(q["levels"][3], -4)
        self.assertEqual(q["sufficient"][0], [1, 1])
        self.assertEqual(json.loads(json.dumps(paid.verify(q["tree"]))), q["paths"])
        self.assertEqual(q["prices"][1]["counts"], [])
        for e in range(10):
            d = e + 1
            g = (d // 2, (d + 1) // 2, (d + 1) // 2)
            self.assertEqual(sum(g), (3 * d + 1) // 2)
            self.assertTrue(all(x + y > e for x, y in combinations(g, 2)))

        def audit(t, d, extra):
            if isinstance(t, int):
                self.assertIn(t, range(35))
                return
            if len(t) == 2:
                self.assertTrue(extra)
                self.assertIn(d, (6, 7, 8))
                self.assertIn(t[0][0][0], (6, 10))
                self.assertEqual(t[1][0][0], 30)
                for q in t:
                    audit(q, d, False)
            else:
                self.assertLessEqual(d, 9)
                if extra:
                    self.assertIn(t[0][0], paid.P)
                for q in t[1:]:
                    audit(q, d + 1, extra)

        audit(q["prices"][2]["tree"], 1, True)
