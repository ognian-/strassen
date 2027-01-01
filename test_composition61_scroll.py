"""Independent finite-field trace, lattice, cycle and deadline checks on LXI."""

import json
import unittest
from itertools import product
from math import gcd
from pathlib import Path

from composition.sixtyone.scroll_field import K, X

BASE = Path(__file__).parent / "artifacts/campaign61"
MOD = 331


def panel(name):
    return json.loads((BASE / f"scroll_{name}.json").read_text())


def reduce331(pair):
    num, den = pair
    return sum(a * pow(79, i, MOD) for i, a in enumerate(num)) * pow(den, -1, MOD) % MOD


def solve(rows, n):
    p = MOD
    a = [list(r) for r in rows]
    for j in range(n):
        k = next(i for i in range(j, len(a)) if a[i][j] % p)
        a[j], a[k] = a[k], a[j]
        inv = pow(a[j][j], -1, p)
        a[j] = [x * inv % p for x in a[j]]
        for k, r in enumerate(a):
            if k != j and r[j] % p:
                a[k] = [(x - r[j] * y) % p for x, y in zip(r, a[j], strict=True)]
    assert not any(row[-1] for row in a[n:])
    return [r[-1] for r in a[:n]]


def trace_crosscheck(index):
    """Use 55 samples on an independent Fourier grid, without polynomial reduction."""
    p = MOD
    surface = panel("surface")
    rec = panel("period")[index]
    data = surface["sections"][index]["coefficients"]
    s = {v: reduce331(k) for v, k in data.items()}
    d, h, k, w, ci, ri, si = (s[v] for v in ("d", "h", "k", "omega", "c", "r", "s"))
    ci, ri, si = (pow(u, -1, p) for u in (ci, ri, si))
    M = [[reduce331(x) for x in r] for r in panel("basis")["M"]]
    pts = list(
        product(
            [pow(79, 3 * i, p) for i in range(11)], [pow(64, i, p) for i in range(5)]
        )
    )
    assert len(set(pts)) == 55
    # Images of all 45 coboundaries plus the plane pullback at each grid point.
    images = []
    samples = []
    for t, z in pts:
        a, A = (z - h * t * t) % p, (t * z - d) % p
        Q = [
            (A * A - 3 * d * d + k * t**3) % p,
            (a * a - 3 * h * h * t**4 + k * t) % p,
            3 * w * t * t % p,
        ]
        f = 2 * A * z + 3 * k * t * t
        g = -4 * h * t * a - 12 * h * h * t**3 + k
        J = (
            Q[2] * (2 * a * f - 2 * A * t * g)
            + 6 * w * t * (2 * A * t * Q[1] - 2 * a * Q[0])
        ) % p
        images.append(
            [q * t**i * z**j % p for q in Q for j in range(3) for i in range(6 - j)]
            + [J]
        )
        samples.append((t, a, A, (-h * t**3 - t * z - d) % p))
    # Solve directly for a functional on evaluation vectors.  Dual frequencies
    # (i,j) select all 40 canonical coefficients, including the constant.
    dual = [
        [pow(t, -i, p) * pow(z, -j, p) % p for t, z in pts]
        for j in range(5)
        for i in range(10 - j)
    ]
    eqs = [
        [sum(x * y for x, y in zip(row, r, strict=True)) % p for r in dual]
        + [int(u == 45)]
        for u, row in enumerate(zip(*images, strict=True))
    ]
    weights = solve(eqs, 40)
    grid = [
        sum(x * y for x, y in zip(weights, row, strict=True)) % p
        for row in zip(*dual, strict=True)
    ]

    scale = (
        -6
        * reduce331(surface["determinant"])
        * ri
        * si
        * ci**2
        * pow(s["C2"], -2, p)
        % p
    )
    assert scale == reduce331(rec["scalar"])
    checks = 0
    for C in (80, -80):
        values = []
        for t, a, A, _ in samples:
            v = (ci * t, C * a, C * A, ri, si * t * t)
            y = [sum(x * b for x, b in zip(row, v, strict=True)) % p for row in M]
            assert (
                sum(y[i] ** 2 * y[(i + 1) % 5] for i in range(5))
                + s["theta3"] * (ci * t) ** 3
            ) % p == 0
            values.append([*y, ci * t % p])
        for (i, j, k), coeff in rec["coefficients"].values():
            val = sum(
                w * z[-1] * v[i] * v[j] * v[k]
                for w, z, v in zip(grid, samples, values, strict=True)
            )
            assert (scale * val - C * reduce331(coeff)) % p == 0
            checks += 1
    return checks


class Scroll(unittest.TestCase):
    def test_trace_both_signs(self):
        for j in (0, 1):
            self.assertEqual(trace_crosscheck(j), 40)

    def test_chart(self):
        d = panel("chart")
        self.assertEqual(d["degree"], 33**4)
        self.assertEqual(d["shifted"], [18, 6, 12, 9, 27, 21])
        W = d["W"]
        B = d["power"]
        for i, j in product(range(6), repeat=2):
            self.assertEqual(sum(W[i][t] * B[t][j] for t in range(6)), 33 * (i == j))
        self.assertEqual([t for t, _, w in d["weights"] if sum(w) != 9], [11, 22])
        self.assertNotEqual(d["old_terminal"], [0] * 5 + [33])

    def test_signed_lattice(self):
        data = panel("normal")
        A, B = [K(*f["u"]) for f in data["families"]]
        self.assertEqual(A * K(*data["second_in_first"]), B)
        L = panel("lattice")
        self.assertEqual(L["joint_in_dual"], [1] * 20)
        self.assertEqual(L["first_in_dual"], [1] * 15 + [3] * 5)
        self.assertEqual(L["second_in_dual"], [1] * 15 + [3] * 5)
        delta = K(*L["delta"])
        # Independent unimodularity witness from the orbit team.
        tau = delta * (A - B * X**31)
        self.assertEqual([tau.d, (1 / tau).d], [1, 1])
        self.assertEqual(L["form_fermat"], [33**4] * 18 + [11 * 33**4] * 2)
        for f, r in zip(data["families"], panel("calendar")["recipes"], strict=True):
            t = K(*f["u"])
            self.assertEqual(t * K(*f["recipe"]), 1)
            n, x = r["uncorrected"]
            self.assertEqual(n, 2051)
            self.assertEqual((sum(x), sum(bool(b) for b in x)), (0, 19))
            self.assertEqual(t * K(x), 1)
            self.assertEqual(r["overlap"][:4], [35, 0, 0, 8])
        self.assertEqual(len([s for s in range(33) if gcd(s, 33) == 1]), 20)

    def test_support(self):
        support = panel("support")
        self.assertEqual(support["counts"][11][2], [2, 1110, 1080])
        self.assertTrue(all(x[-1] for x in support["boundary"]["directrix"]))
        ranks = panel("restrict")
        self.assertEqual(ranks["degenerate"]["rank"], 78)
        for rec in ranks["sections"]:
            self.assertEqual(rec["rank"], 1365)
            self.assertEqual(len(set(rec["pivots"])), 1365)
            self.assertFalse(rec["missing"])

    def test_descent(self):
        W = panel("hyperplane")
        self.assertEqual(W["size"], 66)
        self.assertEqual(W["fields"], [[30] * 33] * 2)
        self.assertEqual(
            W["mixed"], [[30 if i == j else 60 for j in range(3)] for i in range(3)]
        )
        D = panel("descent")
        self.assertNotIn(0, D["squares"]["10"])
        self.assertEqual([x[2] for x in D["menus"]], [20, 20, 10, 10, 20, 5])
        self.assertEqual(sum(r[2] for r in D["totals"]), 12540)
        self.assertEqual(sum(n for _, s, n in D["totals"] if s != 1), 1020)
        q = D["partial"]
        for d, minimum in ((12, 20), (24, 70)):
            self.assertEqual(
                min(n for n, degree, _, _ in q["classes"] if degree == d), minimum
            )
        G = q["gram"]
        self.assertEqual(G[0], [40, 20, 20, -45])
        for n, d, c, H in q["classes"]:
            self.assertEqual(
                n,
                sum(x * y * G[i][j] for i, x in enumerate(c) for j, y in enumerate(c)),
            )
            self.assertEqual(120, d * len(H))
            # Reconstruct a trace-one rotation program from each recorded stabilizer.
            todo = {s for s in range(33) if gcd(s, 33) == 1}
            a = K(0)
            while todo:
                j = min(todo)
                shifts = {(j * t) % 33 for t, k in H}
                self.assertEqual(len(shifts), len(H))
                self.assertTrue(shifts <= todo)
                a += sum(X**s for s in shifts)
                todo -= shifts
            self.assertEqual(a, 1)

    def test_decisions(self):
        d = panel("contacts")
        a = panel("normal")
        g, h = a["families"][0]["gram"], a["cross"]
        self.assertEqual(a["families"][1]["gram"], g)
        t = [
            [g[(i - j) % 33] for j in range(33)] + [h[(i - j) % 33] for j in range(33)]
            for i in range(33)
        ]
        t += [
            [h[(j - i) % 33] for j in range(33)] + [g[(i - j) % 33] for j in range(33)]
            for i in range(33)
        ]
        t += [[-a for a in row] for row in t]
        self.assertEqual(d["signed"]["prefix"], [11, 12, 21, 23, 32, 33])
        for N in (33, 66):
            self.assertTrue(
                all(any(row[j] for j in d["polar"][str(N)]["schedule"]) for row in t)
            )
            for title in ("signed", "zeros"):
                q = d[title][str(N)]
                rows = list(
                    dict.fromkeys(
                        tuple(x if title == "signed" else int(x != 0) for x in row[:N])
                        for row in t
                    )
                )
                self.assertEqual(len(rows), q["classes"])
                self.assertEqual(
                    len({tuple(z[j] for j in q["schedule"]) for z in rows}), len(rows)
                )
                for i, row in enumerate(rows):
                    node = q["adaptive"]["tree"]
                    depth = 0
                    while isinstance(node, list):
                        k, children = node
                        node = children[str(row[k])]
                        depth += 1
                    self.assertLessEqual(depth, 5 if title == "signed" else 7)
                    self.assertEqual(node, i)


if __name__ == "__main__":
    unittest.main()
