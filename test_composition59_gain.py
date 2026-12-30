"""Independent finite differences, all loss classes and a direct minimax check."""

import itertools
import unittest
import warnings

import numpy as np
from scipy.optimize import OptimizeWarning, linprog

from composition.fiftyeight.priority import decode
from composition.fiftynine.readout import INDEX, PHASE, TGT, evaluate, setup
from composition.fiftyseven.contextdate import SETS, U, labels
from composition.fortyseven.common import past


def sites(e):
    return setup(sorted(np.roots([1, 0, -1, -0.25]), key=lambda v: (v < 0, v)), e)


class Gain(unittest.TestCase):
    def test_speeds(self):
        z = past(59, "poles")
        P, G, _ = sites(0.0)
        step = 1e-6
        l, r = sites(-step)[0], sites(step)[0]
        for line, d in z["lines"].items():
            idx = [INDEX.index(j) for j in line]
            v = (np.linalg.det(r[idx]) - np.linalg.det(l[idx])) / (2 * step)
            self.assertAlmostEqual(v, d["slope"][0] / z["denominator"], places=4)
            for h, tab in d["residues"]:
                for hit, (a, b, _) in tab.items():
                    y = []
                    for j in idx:
                        opts = (
                            [int(a) for a in hit[1:]]
                            if hit.startswith(INDEX[j])
                            else [0, 1]
                        )
                        R = np.array([PHASE[i] for i in opts], dtype=float).T
                        y.append(np.linalg.solve(R, [G[j].real, G[j].imag]).sum(0))
                    plane = np.array(
                        [P[INDEX.index(h)] @ np.linalg.solve(M[idx], y) for M in (l, r)]
                    )
                    expected = np.max(abs((plane[1] - plane[0]) * step / 2))
                    self.assertAlmostEqual(
                        expected, (a + b) / 2 / z["denominator"], places=4
                    )

    def test_real_minimax(self):
        P = sites(0.001)
        lost = {("a", 1), ("a", 3)}
        skip = "bc"
        S = "adefi"
        got, residual, tag, _ = evaluate(P, skip, S, lost)
        A = np.array(
            [
                P[2][i, j]
                for i, h in enumerate(INDEX)
                for j in range(2 if h in skip else 4 if h in S else 3)
                if (h, j) not in lost
            ]
        )
        n = len(A)
        # Work only in the original 36 monomials. Upper and lower bounds on
        # each coefficient use the same additional variable.
        u, norms, v = np.linalg.svd(A.T, full_matrices=False)
        self.assertEqual(sum(norms > 1.0e-10), 24)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", OptimizeWarning)
            r = linprog(
                np.r_[np.zeros(n), 1.0],
                A_ub=np.c_[np.vstack((np.eye(n), -np.eye(n))), -np.ones(2 * n)],
                b_ub=np.zeros(2 * n),
                A_eq=np.c_[v[:24], np.zeros(24)],
                b_eq=(u[:, :24].T @ TGT[:, tag[2]]) / norms[:24],
                bounds=(None, None),
                options={"threads": 1},
            )
        self.assertTrue(r.success, r.message)
        self.assertLess(np.max(abs(A.T @ r.x[:-1] - TGT[:, tag[2]])), 1.0e-7)
        self.assertAlmostEqual(got, r.fun, places=3)
        self.assertLess(residual, 1e-7)

    def test_counterexample(self):
        bank = past(59, "coefficient")[1]
        cut = bank["steps"][3]
        self.assertEqual(cut[4], [1, "adefi", "h"])
        self.assertEqual(cut[5][0], 0)
        self.assertEqual(bank["examples"]["adefi"]["bc"], 4)
        self.assertEqual(bank["examples"]["adefi"]["bh"], 0)
        self.assertTrue(5.64 < cut[2] < 5.7)
        for e, v, _, tag, z in past(59, "readout")["one_fault"]:
            self.assertEqual(tag, ["h", 2, 17])
            self.assertAlmostEqual(v, cut[2], places=4)
            self.assertAlmostEqual(z, v * 1.0e-9 / abs(e), places=6)

    def test_all_revelations(self):
        for state, menus in zip(
            past(59, "coefficient"), past(59, "gainmenus"), strict=True
        ):
            steps = state["steps"]
            codes = {(line, j, h, r): k for k, (line, j, h, r), *rest in steps}
            lines = past(59, "poles")["lines"]
            offers = {}
            for s in SETS:
                name = labels(s)
                count = 2 if s else 3
                if (U ^ s).bit_count() < count:
                    offers[s] = [
                        (0, i)
                        for i in (0, 1, 2, 4, 8, 16, 32, 64, 128, 256)
                        if not i & s and bool(i) == (s != U)
                    ]
                    continue
                bids = []
                for l in itertools.combinations(labels(U ^ s), count):
                    tag = "".join(l)
                    case = next((x for x in lines if set(l) <= set(x)), None)
                    c = 0
                    if case and (not name or set(case) & set(name)):
                        j = next(iter(set(case) - set(l)), "-")
                        peaks = []
                        for h, d in lines[case]["residues"]:
                            b = state["phases"] == 4 and h in name
                            a = max(
                                row[0]
                                for pair, row in d.items()
                                if pair[0] == j
                                and (len(pair) == 1 or int(pair[2]) < state["phases"])
                            )
                            loc = (
                                str(INDEX.index(h) % 3)
                                if case in ("abc", "def", "ghi")
                                else h
                            )
                            peaks.append((a * (15 if b else 55), (case, j, loc, b)))
                        c = codes[max(peaks)[1]]
                    bids.append((c, decode(tag)))
                offers[s] = bids
            for row in menus["levels"]:
                idx = row["k"]
                level = menus["opens"][idx - 1][0] if idx else 0
                leaves = [decode(x) for x in row["joint"]]
                self.assertTrue(
                    all(any(not u & decode(p) for p in row["parents"]) for u in leaves)
                )
                for q in (leaves, list(map(decode, row["plain"]))):
                    for s, opts in offers.items():
                        feasible = [t for rank, t in opts if rank <= level]
                        if feasible:
                            self.assertTrue(
                                any(t & x == t for t in feasible for x in q)
                            )
                        else:
                            self.assertTrue(s and any(x & ~s for x in q))
            self.assertEqual(
                state["seen"],
                [36, 118, 118, 118, 118, 118, 127]
                if state["phases"] == 4
                else [28] * 6 + [37],
            )
