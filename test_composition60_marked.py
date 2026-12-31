"""Independent substitutions for the LX clock, frame and storage experiments."""

import json
import unittest
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from math import exp, fsum, gcd, lcm, log, pi, sqrt
from pathlib import Path

import numpy as np
from mpmath import mp
from sympy import ZZ, Matrix, kronecker_product
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parent / "artifacts" / "campaign60"
WORDS = {"W": "EENDENENDDND", "V": "EENDNDENDDEN"}
L = log(2)
D = (pi - 2 * L, pi + 2 * L)


def panel(name):
    return json.loads((ROOT / ("marked" + name + ".json")).read_text())


@cache
def data(tag, j, clock=(0, 2, 1)):
    # Dyadic coefficients are exact at this size. Evaluate their
    # logarithmic derivatives directly from the cumulative exponents.
    A = []
    B = []
    da = []
    db = []
    S = T = 0
    for i in range(j % 12, j % 12 + 12):
        c = WORDS[tag][i % 12]
        r = clock[(i + j // 12) % len(clock)]
        p = (-1) ** r * ((c == "E") - (c == "D"))
        dp = r * (-1) ** r * ((c == "D") - (c == "N"))
        A.append(2.0 ** (2 * S - p))
        B.append(2.0 ** (2 * S))
        da.append(A[-1] * (2 * T - dp))
        db.append(-2 * B[-1] * T)
        S += p
        T += dp
    K = 8 + 4 * pi**2
    C = K * (1 + pi / 2) - pi**3 / 12
    a, b = fsum(da), fsum(db)
    return (fsum(A), fsum(B)), (a, b), L * (a * C + b * K)


def move(t, j, d):
    return t, j - j % 12 + (j + d) % 12


class Clock(unittest.TestCase):
    def test_slopes(self):
        m = panel("motion")
        cat = defaultdict(list)
        for t, j in product("WV", range(36)):
            cat[data(t, j)[0]].append([t, j])
        self.assertEqual(m["cohorts"], [v for v in cat.values() if len(v) > 1])
        for (t, j), (x, y) in m["projective"]:
            _, (a, b), _ = data(t, j)
            self.assertEqual(a * y, b * x)
            self.assertEqual(gcd(x, y), 1)
        self.assertEqual(len({tuple(w) for _, w in m["projective"]}), 32)
        row = panel("clock")
        for clock, key in [((0, 2, 1), "ordinary"), ((0, 1), "shortcut")]:
            ties = [
                [i, j]
                for i, j in product(range(12 * len(clock)), repeat=2)
                if data("W", i, clock)[0] == data("V", j, clock)[0]
            ]
            self.assertEqual(row[key]["sixth_ties"], ties)
        z = []
        for i, j in row["ordinary"]["sixth_ties"]:
            q = abs(log(abs(data("W", i)[2] / data("V", j)[2]))) * 2051.4
            z.append(q)
        self.assertEqual([int(q) for q in z], row["wrap"]["floors"])
        self.assertGreater(min(abs(q - round(q)) for q in z), 0.1409)
        self.assertEqual(len(row["exceptional"]), 81)

    def test_public_height(self):
        p = panel("prefix")
        self.assertEqual([x[0] for x in p["tails"][2]], [28224, 456])
        with mp.workdps(50):
            for h, (_, _, (a, b, u, v)) in enumerate(p["early"]):
                # Direct sums, no one-letter composition or interval path.
                z = mp.fsum(
                    2 * mp.j**n / ((n + 1) * (n + 2) * (n + 3)) for n in range(h + 1)
                )
                q = mp.log(2) * (3 + 2 * z.imag) / (1 - z.real) - mp.pi
                K = 8 + 4 * mp.pi**2
                C = K * (1 + mp.pi / 2) - mp.pi**3 / 12

                def measure(choice, q=q, C=C, K=K):
                    (which, tag), j, sign = choice
                    clock = (0, 2, 1) if which == "O" else (0, 1)
                    answer = s = 0
                    for i in range(j % 12, j % 12 + 12):
                        r = clock[(i + j // 12) % len(clock)]
                        x = {"E": 1, "N": mp.j, "D": -1 - mp.j}[WORDS[tag][i % 12]]
                        t = (-1) ** r * (x * mp.exp(mp.j * r * q * sign)).real
                        answer += C * 2 ** (2 * s - t) - K * 2 ** (2 * s)
                        s += t
                    return answer

                self.assertTrue(a < (measure(v) - measure(u)) * p["denominator"] < b)
        self.assertTrue(87 < data("V", 28)[2] < 88)
        self.assertTrue(-113 < data("V", 29)[2] < -111)

    def test_calibration(self):
        row = panel("clock")
        a, b = 1 - L, (pi - 3) / 2
        q = a * a + b * b
        polar = [sum(pair) / 2e9 for pair in row["polar_billionths"]]
        self.assertAlmostEqual(sum(x * x for x in polar), 2, 8)
        observers = {
            "parallel": [1, 1],
            "direction": [-(a + b) / q, (a - b) / q],
            "whole": [sqrt(2)] * 2,
            "log_multiplier": [2 * x for x in D],
            "linear_optimum": polar,
        }
        for key, obs in observers.items():
            for mirror in (False, True):
                candidates = []
                for i, j in row["ordinary"]["sixth_ties"]:
                    for r, s in product(range(2), repeat=2):
                        if r != s and key == "whole":
                            continue
                        x = data("W", i)[2] * D[r]
                        y = data("V", j)[2] * D[s]
                        u, v = obs[r], obs[s]
                        num = abs(x * v - u * y)
                        if mirror and key != "log_multiplier":
                            num = min(num, abs(x * v + u * y))
                        candidates.append(num / min(abs(x) + abs(u), abs(y) + abs(v)))
                predicted = row["prices"][key][int(mirror)]["gap_billionths"][0]
                self.assertAlmostEqual(min(candidates), predicted / 1e9, 8)

    def test_motion(self):
        m = panel("motion")
        fixed = m["resonant"][1]
        for k in range(1, 6):

            def values(t, sites):
                return {
                    tuple(data(*move(t, s, d))[0] for d in sites) for s in range(36)
                }

            maxsite = min(
                (
                    max(S)
                    for S in combinations(range(12), k)
                    if S[0] == 0 and not values("W", S) & values("V", S)
                ),
                default=None,
            )
            self.assertEqual(maxsite, max(fixed[k - 1][1] or [], default=None))
        # Verify every archived drift path independently, with direct logs.
        for key, table in panel("drift").items():
            for n, row in enumerate(table, 2 if key == "adjacent" else 1):
                sites = list(range(n)) if key == "adjacent" else [0, n]
                for lower, (x, i, d, y, j, e), etas in row.values():
                    ratios = []
                    for t, z in zip(sites, etas, strict=True):
                        u, _, a = data(*move(x, i, d * t))
                        v, _, b = data(*move(y, j, e * t))
                        self.assertEqual(u, v)
                        r = log(abs(a / b)) + z * log(D[1] / D[0])
                        self.assertLess(abs(r), log(8))
                        ratios.append(r)
                    changes = [
                        abs(r - ratios[i - 1]) / ((sites[i] - sites[i - 1]) % 12)
                        for i, r in enumerate(ratios)
                    ]
                    self.assertAlmostEqual(exp(max(changes) / 6), lower / 1e9, 8)

    def test_adaptive(self):
        j = panel("guide")
        labels = j["levels_x100"]
        for drop, (cw, cv) in j["without_one"]:
            sites = [t for t in range(12) if t != drop]
            for (tag, pos, sign), (parity, cap) in zip(
                [("W", 24, -1), ("V", 34, 1)], (cw, cv), strict=True
            ):
                x = []
                for i, b in zip(sites, parity, strict=True):
                    slope = data(*move(tag, pos, sign * i))[2]
                    q = labels[i] / 100 - log(abs(slope)) - int(b) * log(D[1] / D[0])
                    self.assertTrue(0 < q < log(8))
                    x.append(q)
                self.assertLess(cap, 469000)
                self.assertLess(
                    max(
                        abs(z - x[i - 1]) / ((sites[i] - sites[i - 1]) % 12)
                        for i, z in enumerate(x)
                    ),
                    cap / 1e6,
                )
        decisions = {}
        final = set()
        for (i, d), queries in j["nominal_policies"]:
            prefix = ""
            for t in queries:
                self.assertEqual(decisions.setdefault(prefix, t), t)
                prefix += j["nominal"][(i + d * t) % 12]
            self.assertTrue(set(range(4, 8)) <= {(i + d * t) % 12 for t in queries})
            self.assertLessEqual(len(queries), 7)
            final.add(prefix)
        self.assertEqual(len(final), 24)
        self.assertFalse(final & decisions.keys())
        # Dual recursion. At every first address, one fine answer beginning
        # on A already defeats any policy with five further questions.
        words = []
        for i, d in product(range(12), (-1, 1)):
            if j["fine"][i] == "A":
                points = [(i + d * t) % 12 for t in range(12)]
                word = tuple(labels[k] for k in points)
                goals = frozenset(t for t, x in enumerate(points) if 4 <= x < 8)
                words.append((word, goals))

        @cache
        def adversary(S, paid):
            if any(len(paid | words[i][1]) > 6 for i in S):
                return True
            if all(words[i][1] <= paid for i in S):
                return False
            for t in set(range(12)) - paid:
                answers = defaultdict(list)
                for i in S:
                    answers[words[i][0][t]].append(i)
                if not any(adversary(tuple(g), paid | {t}) for g in answers.values()):
                    return False
            return True

        self.assertTrue(adversary(tuple(range(len(words))), frozenset({0})))


def octonion():
    e = np.eye(8, dtype=np.int64)
    J = np.zeros((8, 8, 8), dtype=np.int64)
    J[0] = e
    for i in range(1, 8):
        J[i, :, 0] = e[:, i]
        J[i, :, i] = -e[:, 0]
    for cycle in (
        (1, 2, 3),
        (1, 4, 5),
        (1, 7, 6),
        (2, 4, 6),
        (2, 5, 7),
        (3, 4, 7),
        (3, 6, 5),
    ):
        for t in range(3):
            i, j, k = cycle[t:] + cycle[:t]
            J[i, :, j] = e[:, k]
            J[j, :, i] = -e[:, k]
    return J


class Loop(unittest.TestCase):
    def test_loop(self):
        J = octonion()
        I = J[0]

        def frame(cols):
            U = np.array([I[0], *[I[abs(j)] * (1 if j > 0 else -1) for j in cols]]).T
            for i, j in enumerate(cols, 1):
                np.testing.assert_array_equal(
                    U @ J[i] @ U.T, J[abs(j)] * (1 if j > 0 else -1)
                )
            self.assertEqual(round(np.linalg.det(U)), 1)
            return U

        g = frame((-3, -7, -4, -5, -6, -2, 1))
        h = frame((-6, -2, 4, 7, 1, 5, 3))
        data = panel("gauge")["cycles"]
        pos = g.T @ (I - J[1])
        R = h.T @ (I - J[1]) @ np.linalg.matrix_power(pos, 5)
        self.assertEqual(
            Matrix(R.tolist()).charpoly().all_coeffs(),
            [1, -8, 0, 0, 0, 0, 0, -(8**7), 8**8],
        )
        Q = Matrix(R.tolist()) / 8
        X = Matrix(I.tolist())
        U = Matrix.hstack(*[(Q**k) * X[:, 0] for k in range(7)], X[:, 7] - X[:, 0])
        self.assertEqual(8 * U.det(), 1)
        self.assertEqual(Q * U, U[:, [1, 2, 3, 4, 5, 6, 0, 7]])
        for k in (1, 2, 3, 7):
            for d in (-8, 8):
                A = X - (d * Q) ** k
                factors = smith_normal_form(A, domain=ZZ).diagonal()
                divisor = gcd(k, 7)
                self.assertEqual(
                    list(map(abs, factors)),
                    [1] * (7 - divisor)
                    + [abs(1 - d**k)]
                    + [abs(1 - d ** (k * 7 // divisor))] * divisor,
                )
        for modulus, target in [
            (5, None),
            (25, None),
            (11, 5),
            (121, 5),
            (7, 1),
            (3, 1),
        ]:
            first = None
            for k in range(1, 21):
                divisor = gcd(7, k)
                counts = [
                    gcd(modulus, 1 - d**k)
                    * gcd(modulus, 1 - d ** (7 * k // divisor)) ** divisor
                    for d in (-8, 8)
                ]
                if counts[0] != counts[1]:
                    first = k
                    break
            self.assertEqual(first, target)
        F = []
        for mask, (bit, w) in enumerate(data["bits_and_conjugators"]):
            U = I
            for i in w:
                U = U @ J[i]
            P = I
            for i, link in enumerate([g] * 5 + [h]):
                P = link.T @ (I - (-1) ** (mask >> i & 1) * J[1]) @ P
            np.testing.assert_array_equal(P, (-1) ** bit * U @ R @ U.T)
            F.append(bit)
        self.assertEqual(
            [k for k in range(64) if all(F[i] == F[i ^ k] for i in range(64))],
            data["kernel"],
        )
        for t, word in enumerate(("++-+--", "--+-++")):
            for i in range(6):
                m = sum((z == "-") << j for j, z in enumerate(word[i:] + word[:i]))
                self.assertEqual(F[m], 1 - t)
            self.assertEqual(
                data["det"][t], (1 + (-1) ** t * 8) * (1 + (-1) ** t * 8**7)
            )
        self.assertEqual(
            len(set.intersection(*map(set, data["missing_destination"]))), 2
        )

    def test_knot_marks(self):
        I = np.eye(2, dtype=np.int64)

        def M(w):
            T = I
            for x in w:
                sign = 1 if x.islower() else -1
                T = T @ np.array(
                    [[1, sign], [0, 1]] if x.lower() == "a" else [[1, 0], [-sign, 1]]
                )
            return T

        for b in panel("gauge")["braids"]:
            N = np.array(b["line"]).reshape(2, 2)
            self.assertFalse(np.any((N @ N) % 7))
            blocks = dict(zip("+-", b["blocks"], strict=True))
            for t, word in enumerate(("++-+--", "--+-++")):
                for i in range(6):
                    T = M("".join(blocks[x] for x in word[i:] + word[:i]))
                    self.assertEqual(T.ravel().tolist(), b["matrices"][t][i])
                    np.testing.assert_array_equal(
                        T % 7, (I + b["coordinates"][t][i] * N) % 7
                    )
                    hits = []
                    for s in b["count_suffixes"]:
                        Z = T @ M(s)
                        self.assertEqual(np.trace(Z) % 2, 1)
                        if int(np.trace(Z) - 2) % 7 == 0:
                            hits.append(s)
                    self.assertEqual(len(hits), t)
                    if i % 2 and t:
                        self.assertEqual(hits, [b["one_move"]])
            for w, n, h, records in b["two_crossings"] + b["immune"]:
                T = M(w)
                self.assertEqual(np.trace(T) % 2, 1)
                vals = [
                    [abs(2 - int(np.trace(np.array(z).reshape(2, 2) @ T))) for z in row]
                    for row in b["matrices"]
                ]
                self.assertEqual(vals, records)
                for inverse, goal in [(False, n), (True, h)]:
                    a, c = map(set, vals)
                    if inverse:
                        U = M(w[::-1].swapcase())
                        for S, row in zip((a, c), b["matrices"], strict=True):
                            S.update(
                                abs(2 - int(np.trace(np.array(z).reshape(2, 2) @ U)))
                                for z in row
                            )
                    observed = next(
                        (
                            k
                            for k in range(1, 25)
                            if not {x % 2**k for x in a} & {x % 2**k for x in c}
                        ),
                        None,
                    )
                    self.assertEqual(observed, goal)


def installed():
    A = Matrix(
        [
            [1, 0, 0, 1, -1, 0, 1],
            [0, 0, 1, 0, 1, 0, 0],
            [0, 1, 0, 1, 0, 0, 0],
            [1, -1, 1, 0, 0, 1, 0],
        ]
    )
    B = Matrix([[-1, 0, 0, 1], [0, 0, -1, 0], [0, -1, 0, 0], [-1, 1, -1, -1]])
    return kronecker_product(A, B)


class Storage(unittest.TestCase):
    def test_smith(self):
        W = installed()
        for row in panel("banks")["installations"]:
            sel = row["sel"]
            free = sorted(set(range(28)) - set(sel))
            T = Matrix.zeros(16, 49).row_join(W[:, free] / 2)
            if row["signs"]:
                n = len(sel)
                cycle = Matrix.zeros(n, n)
                for i, s in enumerate(row["signs"]):
                    cycle[i, i] = -2 * s
                    cycle[i, (i + 1) % n] = 1
                payment = W[:, sel] * cycle.inv() / 4
                T = T.row_join(payment).row_join(payment)
            else:
                for i in sel:
                    T[:, i] = -W[:, i] / 2
                    T = T.row_join(W[:, i] / 4).row_join(W[:, i] / 4)
            freq = Counter(lcm(*(int(x.q) for x in T[:, j])) for j in range(T.cols))
            self.assertEqual(freq, dict(row["individual"]))
            scale = lcm(*freq)
            self.assertEqual(
                row["prices"], [scale // gcd(scale, b) for b in (1, 2, 88)]
            )
            smith = smith_normal_form(scale * T, domain=ZZ)
            index = 1
            two = four = 0
            for x in smith.diagonal():
                n = scale // gcd(scale, int(x))
                index *= n
                two += int(n % 4 == 2)
                four += int(n % 4 == 0)
            self.assertEqual(
                [index, four, two], [row["full_index"], row["base4"], row["base2"]]
            )

    def test_prices_and_width(self):
        L = panel("local")
        W = installed()[:, L["labels"]]
        C = 2**24 - 1
        self.assertEqual(
            L["columns"],
            [sum(int(t % 2) << i for i, t in enumerate(W[:, j])) for j in range(24)],
        )
        for i in range(24):
            x = 0
            for n in range(24):
                x ^= L["columns"][(i + n) % 24]
                self.assertNotEqual(x, 0)
        for t in L["paths"]:
            self.assertFalse(any(sum(W[i, j] for j in t) % 2 for i in range(16)))
        for k, parts in enumerate(L["parts"], 8):
            self.assertEqual(sorted(j for p in parts for j in p), list(range(24)))
            self.assertEqual(len(parts), k)
            self.assertTrue(all(max(p) - min(p) < 3 for p in parts))
        for item in panel("banks")["classes"]:
            g = item["g"]
            groups = item["groups"]
            if g == 1:
                words = [0, *[1 << i for i in range(1, 24)]]
            else:
                toggles = [
                    sum(1 << j for j in part) for part in groups if 0 not in part
                ]
                words = [
                    item["representative"]
                    ^ sum(t for t, x in zip(toggles, bits, strict=True) if x)
                    for bits in product(range(2), repeat=len(toggles))
                ]
                self.assertEqual(len(set(words)), item["count"])
            for x in words:
                image = W * Matrix(
                    [(-1 if x >> i & 1 else 1) * (1 << i) for i in range(24)]
                )
                self.assertEqual(gcd(C, *map(int, image)), g)


if __name__ == "__main__":
    unittest.main()
