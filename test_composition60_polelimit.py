"""Independent monomial, trajectory, prefix and disclosure checks on nine sites."""

import unittest
import warnings
from functools import reduce
from itertools import product
from operator import and_, or_

import numpy as np
from mpmath import mp
from scipy.optimize import OptimizeWarning, linprog

from composition.fiftyeight.priority import decode
from composition.fiftynine.readout import TGT
from composition.fiftyseven.contextdate import SETS, labels
from composition.sixty.polelimit import SITE
from composition.sixty.polelimit_cap import ALL, THREE, TWO
from composition.sixty.polelimit_fault import banks, chart, decoders, system
from composition.sixty.polelimit_front import DEN, load, traces


def continuation(e):
    points = []
    for k in range(3):
        for guess in [1.1, -0.8, -0.25]:
            t = mp.findroot(lambda x: x**3 - x - mp.mpf(1) / 4, guess)
            z = mp.expjpi(mp.mpf(2 * k) / 3) / t
            for _ in range(5):
                r = mp.conj(z) - 1 / z + z * z / 4 - e * (1 + 2j)
                a = 1 / z**2 + z / 2
                z -= (mp.conj(a) * r - mp.conj(r)) / (abs(a) ** 2 - 1)
            points.append(z)
    P = mp.matrix([[1, z.real, z.imag] for z in points])
    Z = [1 / z for z in points]
    lam = [z * z / mp.fprod(z - w for w in Z if w != z) for z in Z]
    D = mp.matrix(
        [
            [L * z**a * mp.conj(z) ** b for L, z in zip(lam, Z, strict=True)]
            for a, b in product(range(3), repeat=2)
        ]
    )
    return e, P, 2 * (D**-1)


def finite(chart):
    e, P, G = chart
    d = [1, 1j, mp.mpc(-3, 4) / 5, mp.mpc(-3, -4) / 5]

    def target(h, col):
        return G[h, col % 9] * (-1j if col >= 9 else 1)

    def row(line):
        indices = [SITE.index(s) for s in line]
        coeff = (
            e * P * (mp.matrix([[P[h, j] for j in range(3)] for h in indices]) ** -1)
        )

        def price(h, hit, pair, col):
            support = []
            for j in indices:
                u, v = (d[int(x)] for x in (pair if SITE[j] == hit else "01"))
                w = target(j, col)
                support.append(
                    (w.real * (v.imag - u.imag) + w.imag * (u.real - v.real))
                    / (u.real * v.imag - u.imag * v.real)
                )
            i = SITE.index(h)
            z = sum(coeff[i, j] * v for j, v in enumerate(support))
            w = e * target(i, col)
            c = 5 * (z - w.real - w.imag) / 4
            return (
                z,
                abs(c),
                abs(5 * (w.real + 3 * c / 5) / 11),
                abs(c) + abs(w.imag - 4 * c / 5),
            )

        return price

    return row


def literal(phi, s, rank, levels, masks, weak):
    if s == ALL:
        return masks[0]
    if not rank:
        return masks[s ^ ALL]
    best = min(rank.values())
    if best >= levels[phi + 1]:
        return weak[ALL ^ s]
    return reduce(
        or_, (masks[t] for t, r in rank.items() if r <= max(best, levels[phi])), 0
    )


class PoleLimit(unittest.TestCase):
    def test_scaled_planes_at_two_nonzero_points(self):
        record = load()
        with mp.workdps(80):
            radius = mp.mpf(2) ** -43
            step = [finite(continuation(r)) for r in (-radius, radius)]
            n = record["denominator"]
            for key, rows in record["choices"].items():
                a, b = (chart(key[1:4]) for chart in step)
                for h, row in rows.items():
                    for pair, col, R, z, c, d in row["slopes"]:
                        x, y = [read(h, key[4], pair, col) for read in (a, b)]
                        self.assertTrue(R[0] < n * (x[0] + y[0]) / 2 < R[1])
                        for l, r, (i, j) in zip(x[:3], y[:3], [z, c, d], strict=True):
                            self.assertTrue(
                                i < n * (r - l) / (2 * radius) < j, (key, h, col)
                            )

    def test_projective_phase(self):
        ledger = load("polelimit_tie")
        board = load("polelimit_front")["bill"]["4"]
        with mp.workdps(80):
            for sign in (-1, 1):
                e, P, G = frame = continuation(sign * mp.mpf(2) ** -43)
                for j in range(9):
                    x = P[j, 1] + 1j * P[j, 2]
                    raw = 2 + 2 * e * (1 - 2j - 4 * (1 + 2j) / x) * mp.conj(x)
                    self.assertLess(abs(G[j, 4] + G[j, 8] - raw), mp.mpf("1e-66"))
                side = "plus" if sign > 0 else "minus"
                for name, (u, v, w, (lo, hi)) in ledger["per_epsilon_squared"].items():
                    t, model, direction = name.split("_")
                    if direction != side:
                        continue
                    branch = next(
                        q[side][0]["term"]
                        for q in board[model]["steps"]
                        if q["key"].startswith(t + "-")
                    )
                    sample = finite(frame)(t)
                    x, y = [
                        sum(
                            sample(h, "-", "01", column)[3 if idx == 2 else 1]
                            for h, idx, count in sites
                        )
                        for pair, column, sites in branch
                    ]
                    price = ledger["scale"] * (x - y) / e**2
                    self.assertTrue(lo < price < hi, (name, price))
                    self.assertEqual(w, u if x > y else v)

    def test_two_error_monomial_program(self):
        frame = chart(0.001, banks()["prior"])
        A, _, out = system(frame, "bcdfhi", "eg", "c", (0, 2))
        one, two = decoders(out)
        n = len(A)
        # min 2t + sum u_i with u_i >= |c_i|-t.
        u, s, v = np.linalg.svd(A.T, full_matrices=False)
        self.assertEqual(sum(s > 1e-10), 24)
        col = 13
        sides = np.c_[
            np.vstack((np.eye(n), -np.eye(n))),
            -np.ones(2 * n),
            -np.vstack((np.eye(n), np.eye(n))),
        ]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", OptimizeWarning)
            ans = linprog(
                np.r_[np.zeros(n), 2, np.ones(n)],
                A_ub=sides,
                b_ub=np.zeros(2 * n),
                A_eq=np.c_[v[:24], np.zeros((24, 1 + n))],
                b_eq=(u[:, :24].T @ TGT[:, col]) / s[:24],
                bounds=[(None, None)] * n + [(0, None)] * (1 + n),
                options={"threads": 1},
            )
        self.assertTrue(ans.success, ans.message)
        self.assertLess(np.max(abs(A.T @ ans.x[:n] - TGT[:, col])), 1e-7)
        self.assertAlmostEqual(np.sort(abs(two[:, col]))[-2:].sum(), ans.fun, places=3)
        self.assertGreater(np.sort(abs(one[:, col]))[-2:].sum(), ans.fun + 100)
        self.assertLess(np.max(abs(A.T @ two - TGT)), 1e-7)

    def test_cuts(self):
        laws = load("polelimit_front")["bill"]
        for obj in laws["3"].values():
            self.assertEqual(obj["seen"]["open"], [28] * 6 + [37])
        self.assertEqual(laws["4"]["one"]["seen"]["open"], [36] + [118] * 5 + [127])
        self.assertEqual(
            laws["4"]["two"]["seen"]["open"], [38, 144] + [190] * 4 + [199]
        )
        for obj, full in [
            ("one", 127),
            ("together", 127),
            ("two", 199),
            ("frozen", 181),
        ]:
            study = laws["4"][obj]
            self.assertEqual(study["include_equality"]["both"][-1], full + 6)
            for sign in ("plus", "minus"):
                self.assertEqual(study["seen"][sign][-1], full + 18)
                self.assertEqual(study["include_equality"][sign][-1], full + 3)
        cut = laws["4"]["two"]["steps"][5]
        self.assertEqual(cut["witness"], [2, "adfgi", "eh", "bc"])
        self.assertEqual(cut["counts"], [0, 0, 1, 7, 19, 25, 16])
        self.assertAlmostEqual(cut["cap"][0] / DEN, 11.3052604147, places=8)
        self.assertTrue(laws["4"]["two"]["steps"][4]["cap"][1] < DEN * 11.29)
        self.assertTrue(laws["4"]["two"]["steps"][6]["cap"][0] > DEN * 11.31)

    def test_design_and_replay(self):
        record = load("polelimit_phase")
        a, b, c, d, e, f, q, x = [
            np.mean(record["coefficients"][i]) / record["scale"]
            for i in ("A", "B", "C", "D", "E", "F", "q", "root")
        ]
        self.assertAlmostEqual((q * b - a) / q, 108.195110, places=5)
        self.assertAlmostEqual(q * e, 80.301088, places=5)
        self.assertAlmostEqual(
            q * e + f * (1 + x * x) / (2 * x * (x - 1)),
            2 * (c - d * (1 - x) / (1 + x)) / q,
            places=5,
        )
        self.assertAlmostEqual(q * e * (1 + 2**-0.5), 137.082532, places=5)
        for eps, name, S, skip, hit, rows in load("polelimit_fault")["rows"]:
            self.assertEqual(len(rows), 6)
            peak = max(rows, key=lambda x: x[4][0])[4]
            self.assertAlmostEqual(peak[0] / 1000, peak[3], places=6)
            if S == "adefi":
                self.assertEqual(set(peak[1]), {"h2", "i3" if eps > 0 else "f3"})
            if S == "adfgi":
                self.assertEqual(set(peak[1]), {"e2", "h2"})

    def test_cap_all_contexts(self):
        # Direct optimal terminal masks, with every nonempty disclosure sharing
        # its first three purchases and each tag sharing its last three.
        masks = {
            t: sum(1 << j for j, q in enumerate(THREE) if not t & ~q)
            for t in SETS
            if t.bit_count() <= 3
        }
        weak = {t: sum(1 << j for j, q in enumerate(THREE) if t & q) for t in SETS}
        universal = [[masks[0]] * 28 for _ in SETS]
        for phase in (3, 4):
            groups = traces(load(), phase)[0]
            accepted = [[masks[0]] * 28 for _ in SETS]
            for obj in range(4):
                rank = {
                    s: {
                        t: row[obj][1][0] if row[obj] else 0 for t, row in group.items()
                    }
                    for s, group in groups.items()
                }
                levels = [
                    0,
                    *sorted(rank[ALL ^ q][q] for q in TWO if rank[ALL ^ q][q]),
                    10**40,
                ]
                for s, g in rank.items():
                    if 0 in g.values():
                        stable = reduce(or_, [masks[t] for t, r in g.items() if not r])
                        accepted[s] = [stable] * 28
                    else:
                        for k in range(28):
                            accepted[s][k] &= literal(k, s, g, levels, masks, weak)
            for s, k in product(SETS, range(28)):
                universal[s][k] &= accepted[s][k]
            study = load("polelimit_cap")["laws"][str(phase)]
            for policy in [*study["policy"].values(), study["installed"]]:
                self.verify_calendar(accepted, policy)
        for policy in load("polelimit_blind")["policy"].values():
            self.verify_calendar(universal, policy)

    def verify_calendar(self, active, policy):
        prev = 0
        allowed = [7] * 512
        for high, lists in policy["tags"]:
            rows = []
            for parent, entries in zip(policy["parents"], lists, strict=True):
                for q in entries:
                    self.assertFalse(decode(q) & decode(parent))
                rows.append(sum(1 << THREE.index(decode(q)) for q in entries))
            for s in SETS:
                good = reduce(and_, active[s][prev : high + 1])
                allowed[s] &= sum(1 << i for i, row in enumerate(rows) if good & row)
                self.assertTrue(allowed[s], (labels(s), high))
            prev = high + 1
        self.assertEqual(prev, 28)


if __name__ == "__main__":
    unittest.main()
