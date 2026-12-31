"""Independent coefficient, incidence and lattice checks for the LX Lie study."""

import itertools
import json
import unittest
from functools import reduce
from math import comb
from pathlib import Path

import numpy as np
from sympy import Matrix, expand, prod, symbols

from composition.lvi_pilot.transport import mul


def panel(name):
    archive = (
        Path(__file__).parent / "artifacts" / "campaign60" / ("lie" + name + ".json")
    )
    return json.loads(archive.read_text())


I = np.eye(8, dtype=int)
B = I.tolist()
E = np.array([[mul(tuple(x), tuple(y)) for y in B] for x in B]).transpose(0, 2, 1)


def left(a):
    return np.einsum("i,ijk->jk", a, E)


def off(M):
    return M[~np.eye(8, dtype=bool)]


class LieChecks(unittest.TestCase):
    def test_orders(self):
        for name, order in panel("orders")["orders"].items():
            U = Matrix(order["doubled_basis_columns"])
            d = order["dimension"]
            self.assertEqual(abs(U.det()) * order["index_over_coordinate"], 2**d)
            self.assertEqual((U.T * U / 2).det(), order["polar_determinant"])
            for p in (3, 5, 7, 11, 13):
                if str(p) not in order:
                    continue
                q = order[str(p)]
                ns = order["square_planes"] * (2 if p % 4 == 1 else 0)
                nh = order["hex_planes"] * (1 if p == 3 else 2 if p % 3 == 1 else 0)
                self.assertEqual(q["line_weights"].get("4", 0), ns)
                self.assertEqual(q["line_weights"].get("6", 0), nh)
                self.assertEqual(q["directions"], q["shell"] // 2 - ns - 2 * nh)
                self.assertEqual(q["pairs"], q["directions"])
                if d == 8:
                    self.assertEqual(q["left"], q["directions"])
                    self.assertEqual(
                        q["shell"],
                        16
                        * (1 + p**3)
                        * {"graves": 1, "double": 3, "octaves": 15}[name],
                    )
                elif d == 4:
                    self.assertEqual(q["shell"], order["units"] * (1 + p))
                    W = np.array(q["tree"]["left_right_weights"])
                    for i in [0, 1]:
                        self.assertTrue(np.all(W.sum(axis=i) == order["units"]))
                    self.assertEqual(np.count_nonzero(W), q["pairs"])
                    self.assertEqual(q["tree"]["cyclic"], p * (p + 1))
        self.assertEqual(
            [
                panel("orders")["orders"][q]["2"]["left"]
                for q in ["graves", "double", "octaves"]
            ],
            [7, 145, 135],
        )

    def test_lattice_failure(self):
        w = panel("orders")["orders"]["graves"]["3"]["bracket"]
        self.assertEqual(w["cases"], [[2, False, 32, 4, 168], [2, True, 16, 2, 280]])
        f = w["first_not_equal"]
        A, B, D = (Matrix(left(f[k])) for k in ("a", "b", "ab"))
        self.assertTrue(all(x.is_Integer for x in A.inv() * D))
        i, j, num, den = f["bad_inverse_entry"]
        self.assertEqual(((A * B).inv() * D)[i, j] * den, num)
        self.assertNotEqual(num % den, 0)
        self.assertEqual(abs((A * B).det()), abs(D.det()))

    def test_fixed_graph(self):
        data = panel("heritage")
        self.assertEqual(
            data["historic"]["intervals"]["30"]["reduced_betti_start_at_minus_one"],
            [0, 0, 1],
        )
        f = data["fixed"]
        self.assertEqual(len(f["blocks"]), 7)
        self.assertEqual(sum(r["reached_H1"] for r in f["action"]), 8 * 21)
        self.assertEqual(sum(r["all_H1"] for r in f["action"]), 8 * 99)
        for u, v, _, _ in f["square_paths"]:
            self.assertFalse(np.any((left(u) @ v) % 3))
        v = np.array([0, 1, -1, -1])
        u = np.array([1, -1, -1, -1])
        v[-1] *= -1
        z = (v - 2 * u * (u @ v)) % 3
        self.assertTrue(np.array_equal(z, z[0] * np.array([1, 1, 0, 1])))
        f = panel("lifts")["5"]
        self.assertEqual(
            f["components_after_sign_group"],
            {"1": [63], "2": [39], "4": [27], "8": [21]},
        )
        self.assertEqual(
            sorted(
                row["stabilizer"][0] for row in f["blocks"] if row["components"] == 4
            ),
            sorted([*range(1, 8)] * 2),
        )

    def test_marked_chambers(self):
        f = panel("flags")
        for p in (2, 3):
            cell = f[str(p)]
            self.assertEqual(cell["fixed_points"], sum(p**i for i in range(6)))
            self.assertEqual(cell["geometry"]["girth"], 12)
            self.assertEqual(sum(cell["opposite"].values()), cell["outer"] ** 2)
            self.assertEqual(
                cell["opposite"][str(1 + p + p * p)],
                cell["outer"] * (1 + p + p * p + p**3),
            )
        for name, lifts in [
            ("graves", (224, 0, 0)),
            ("double", (32, 576, 0)),
            ("octaves", (0, 0, 1120)),
        ]:
            data = f["3"]["marked"][name]
            local = np.array([[64, 16, 0, 2], [0, 72, 32, 18], [0, 0, 0, 130]])
            counts = lifts @ local
            total = 0
            for k, c in enumerate(counts, 1):
                self.assertEqual(
                    c, k * data["incidences_by_chambers"].get(str(k**3), 0)
                )
                total += int(c) * k**2
            self.assertEqual(total, data["represented_chambers"])
        Z = f["3"]["related"]["actions"][-1]
        self.assertEqual(Z["leaks"]["graves"], [96, 192, 192])
        self.assertEqual(Z["leaks"]["double"], [0, 0, 0])

    def test_sign_optimization(self):
        f = panel("flags")
        for r in range(5):
            for mode in ("public", "common", "independent"):
                for n in (1, 2, 3, 6):
                    k = 4 if mode == "independent" else r
                    coeff = [
                        comb(n, j) * (8 - k) ** (n - j) * k**j for j in range(n + 1)
                    ]
                    if mode == "common":
                        loss = sum(
                            comb(n, j) * (4 - r) ** n for j in range(1, n + 1, 2)
                        )
                        coeff[0] -= loss
                        coeff[1] += loss
                    if n == 2:
                        for p in ("2", "3"):
                            self.assertEqual(
                                f[p]["cost_examples"][str(r)]["smith_two"][mode], coeff
                            )
                    self.assertEqual(
                        f["wire"][mode][str(n)][r],
                        [-(-(8**n) // d) for d in itertools.accumulate(coeff)],
                    )

    def test_installed(self):
        p = panel("products")
        data = p["public"]["example"]
        J, K = (E[i] @ E[j] for i, j in data["axes"])
        for name, n in [("rational", 6), ("field3", 7), ("integral_three", 10)]:
            plan = data[name]
            self.assertEqual(len(plan["x"]), n)
            for i, rec in enumerate(plan["read"]):
                M = np.array(plan["x"]).T @ np.diag(rec["terms"]) @ np.array(
                    plan["y"]
                ) + np.diag(rec["coordinate_terms"])
                err = M - rec["divisor"] * [J, K, -J @ K][i]
                self.assertFalse(np.any(err % 3 if name == "field3" else err))
        for entry in p["transport"]["masks"]:
            k = len(entry["inactive"])
            self.assertEqual(entry["late_fixed_axes"], [0, 0, 16, 28, 44][k])
            self.assertEqual(entry["late_moving_axes"], [0, 0, 28, 28, 49][k])
        for pair, n in p["transport"]["late_pairs"].items():
            self.assertEqual(n, 24 if len(set(pair.replace("/", ""))) == 4 else 22)

    def test_three_then_hodge(self):
        d = panel("nine")
        self.assertEqual(d["orientations"], 24)
        J, K = (E[i] @ E[j] for i, j in d["example"]["axes"])
        plan = d["example"]["terms"]
        X = np.array(plan["x"])
        Y = np.array(plan["y"])
        terms = X[:, :, None] * Y[:, None, :]
        targets = [J, K, -J @ K]
        for M, r in zip(targets, plan["read"], strict=True):
            Q = np.einsum("i,ijk->jk", r["terms"], terms) + np.diag(
                r["coordinate_terms"]
            )
            self.assertTrue(np.array_equal(Q, r["divisor"] * M))
        omega = E[4] @ E[5] @ E[6] @ E[7]
        A = Matrix([off(T).tolist() for T in terms])
        need = Matrix([off(omega @ M).tolist() for M in targets])
        fixed = A.col_join(Matrix([off(omega @ T).tolist() for T in terms[-3:]]))
        self.assertEqual(A.rank(), 9)
        self.assertEqual(A.col_join(need).rank(), 12)
        self.assertEqual(fixed.col_join(need).rank(), 12)

    def test_hedge(self):
        for axes, d in panel("hedge").items():
            J = E[int(axes[0])] @ E[int(axes[1])]
            i, j = d["K"]
            K = E[i] @ E[j]
            L = -J @ K
            p = np.diag([1] * 4 + [-1] * 4)
            goals = {
                "K": K,
                "L": L,
                "Kpartner": p @ K,
                "Lpartner": p @ L,
                "Jpartner": p @ J,
            }
            paid = d["plan"]
            X = np.array(paid["x"])
            Y = np.array(paid["y"])
            self.assertFalse(
                np.any((X.T @ Y + np.diag(paid["read"][0]["coordinate_terms"]) - J) % 3)
            )
            for key, goal in goals.items():
                a = paid["continuations"][key]
                self.assertEqual(len(a["left"]), 2 if key == "Jpartner" else 3)
                total = (
                    X.T @ np.diag(a["paid_mix"]) @ Y
                    + np.array(a["left"]).T @ np.array(a["right"])
                    + np.diag(a["diagonal"])
                )
                self.assertFalse(np.any((total - goal) % 3))

    def test_lower_minor(self):
        h = symbols("h:4")
        a, b, c, d, e, f = [
            h[i] * h[j] for i, j in [(0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2)]
        ]
        d = -d
        M = Matrix([[0, c - d, e - f], [a - b, 0, e + f], [a + b, c + d, 0]])
        self.assertEqual(expand(M.det() - 2 * prod(h) * sum(x**2 for x in h)), 0)

    def test_query_on_new_rotation(self):
        # Rational 3-4-5 rotation, scaled by 5, in the uncalibrated complement.
        U = 5 * I
        U[np.ix_([2, 6], [2, 6])] = [[3, 4], [-4, 3]]
        F = [U @ left(u) @ U.T for u in U]
        self.assertTrue(np.array_equal(F[4] @ I[5], 125 * I[1]))
        allkeys = ["45", "46", "47", "56", "57", "67", "4567"]
        f = panel("query")
        for key, amount, axes in [
            ("first", 8, ["45"]),
            ("complement", 11, ["45", "67"]),
            ("overlap", 18, ["45", "46"]),
            ("three", 22, ["45", "46", "56"]),
            ("four", 33, allkeys),
        ]:
            self.assertEqual(f[key]["slots"], amount)
            Q = Matrix(
                [
                    off(np.outer(a, b)).tolist()
                    for a, b in zip(f[key]["left"], f[key]["right"], strict=True)
                ]
            ).T
            W = Matrix(
                [
                    off(reduce(np.matmul, [F[int(k)] for k in term], I)).tolist()
                    for term in axes
                ]
            ).T
            piv = list(Q.T.rref()[1])
            self.assertEqual(Q * Q[piv, :].inv() * W[piv, :], W)


if __name__ == "__main__":
    unittest.main()
