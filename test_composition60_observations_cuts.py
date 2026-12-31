"""Physical lists and policy branches, material and arithmetic controls."""

import unittest
from fractions import Fraction as Q
from math import comb

from composition.fiftyseven.choicesbase import normalized, past
from composition.sixty import observations_controller as controller
from composition.sixty import observations_joint as joint
from composition.sixty import observations_late as late
from composition.sixty import observations_radial as radial
from composition.sixty import observations_reports as reports


def panel(key):
    return past(60, "observations_" + key)


class Boundaries(unittest.TestCase):
    def test_orders(self):
        for rec, left, right, t in zip(
            panel("joint"), (12683, 16126), (12674, 12557), (109, 33), strict=True
        ):
            self.assertEqual(
                (rec["progress"][-1][1], rec["progress"][-1][-1]), (left, right)
            )
            i, path, H, proof, counts = rec["strict"]
            old = joint.witness(208)
            for k, letter in enumerate(path):
                old = [
                    x - (ord_) * v
                    for x, v in zip(old, joint.V[208 - k], strict=True)
                    for ord_ in ["-0+".index(letter) - 1]
                ]
            self.assertEqual(old, H)
            delete, J, d, z = proof
            self.assertEqual(delete, rec["omission"])
            self.assertLessEqual(max(map(abs, z[:-1])), d)
            self.assertGreater(z[-1], d)
            f = joint.normal(delete)
            self.assertTrue(any(f(joint.V[x]) != 0 for x in range(i)))
            # Radial witness has an independent normal at the final suffix.
            rows = [r for r in range(6) if r != delete]
            v = [
                (-1) ** k
                * joint.det([[joint.V[j][a] for a in rows if a != r] for j in J])
                for k, r in enumerate(rows)
            ]

            def dot(P, v=v, rows=rows):
                return sum(P[a] * b for a, b in zip(rows, v, strict=True))

            self.assertEqual(
                sum(abs(dot(P)) for P in joint.V[1 : i + 1]) * d, abs(dot(old)) * z[-1]
            )
            orientation = 1 if dot(old) > 0 else -1
            X = [
                z[J.index(j)]
                if j in J
                else d * (1 if orientation * dot(joint.V[j]) > 0 else -1)
                for j in range(1, i + 1)
            ]
            for r in rows:
                self.assertEqual(
                    sum(joint.V[j][r] * x for j, x in enumerate(X, 1)), z[-1] * old[r]
                )
            self.assertEqual(counts[-1], [t, 0])
            r = 89 if delete == 2 else 26
            frontier = {old[5 - delete]}
            for j in range(i, t - 1, -1):
                frontier = {x + a * comb(j, r) for x in frontier for a in (-1, 0, 1)}
                frontier = {x for x in frontier if abs(x) <= comb(j, r + 1)}
            self.assertFalse(frontier)

    def test_tables(self):
        record = panel("controller")
        self.assertEqual(sum(z[1] for z in record["types"]), 3404)
        self.assertEqual(record["blind"], [[0], [1, 2, 3], [4], [5, 6], [7]])
        self.assertEqual([len(x) for k, x in record["trade"][:3]], [3, 2, 1])
        self.assertEqual(past(58, "observations")["digits"]["primary"][0], 135)
        for word, n, example, w, r, P in record["types"]:
            nodes = controller.strip(example[:4])
            extra = [nodes[i] for i in example[4:] if i is not None]
            for m in range(16):
                a, b, c, d = [m >> i & 1 for i in range(4)]
                options = {
                    32768: a * b * c * d,
                    57344: (a | b) * c * d,
                    61440: c * d,
                    61568: a * b * c | c * d,
                    61664: c * (a | b | d),
                    65534: a | b | c | d,
                }
                y = tuple(
                    extra
                    + [nodes[i] for j, i in enumerate(controller.SITES) if m >> j & 1]
                )
                self.assertEqual(options[word], int(controller.solve(y, 4) < 0))
                self.assertEqual(options[word], word >> m & 1)
            self.assertEqual([controller.price(word, i) for i in (7, 8)], [w, r])
        charges = [[v for k, v, w in table] for table in record["reacquire"]]
        self.assertEqual(charges[0][:5], [119648, 81648, 68984, 66560, 65184])
        self.assertEqual(charges[1], [119648, 82592])
        self.assertEqual(
            charges[0][4], sum(n * w for t, n, e, w, r, P in record["types"])
        )

    def test_past(self):
        D = panel("radial")
        self.assertEqual(D["seams"][0][3:6], [14, 13, 21])
        self.assertEqual([row[-1] for row in D["seams"][-2:]], [50, 50])
        for r in D["positions"]:
            h = r["read"]
            g = r["other"]
            self.assertEqual(len(h), len(g))
            self.assertEqual(radial.intervals(h), (tuple(map(Q, r["state"])),))
            self.assertTrue(radial.intervals(h + r["suffix"]))
            self.assertFalse(radial.intervals(g + r["suffix"]))
            n, pos = r["truth"]
            for j, a in enumerate(h + r["suffix"]):
                v = ((n + 1) >> (2 * j)) * 9**j
                self.assertEqual(pos % 4, a)
                self.assertTrue(
                    (2 * pos - 1) ** 2 < v - 2 < v - 1 < v < (2 * pos + 1) ** 2
                )
                if j < len(r["d"]):
                    pos = (3 * pos + r["d"][j]) // 2

    def test_sales(self):
        source = past(54, "offers")
        data = panel("late")
        self.assertEqual(len(data["entries"]), 92)
        D = [[2 * x for x in t] for t in source["early"]]
        for positive, (tag, x, y), cost, V, W, R, T, U in data["entries"]:
            if (tag, x, y) not in [(1, 4, 2), (0, 2, 4), (1, 4, 5)]:
                self.assertEqual(cost, 0)
                self.assertEqual(
                    T,
                    normalized(
                        [
                            late.ordinary_bound(16, i, 36, 0 if positive else 2)
                            for i in range(17)
                        ]
                    ),
                )
                continue
            L = [[[4 * t for t in row] for row in m] for m in source["late"]]
            L[tag][x][y] = cost
            self.assertEqual(normalized(late.offers(D, L, 5, positive)), V)
            self.assertEqual(normalized(late.offers(D, L, 2, positive)), W)
            self.assertEqual(normalized(late.finite(V, 16)[-1]), T)
            self.assertEqual(list(late.finite(W, 16)[-1][-1]), U)
            if (tag, x, y) == (1, 4, 5) and cost == (13 if positive else 15):
                self.assertEqual(U, [8 * (cost + 24)] * 2)

    def test_reports(self):
        data = panel("reports")
        self.assertEqual(data["codes"], [list(reports.ONE), list(reports.TWO)])
        self.assertFalse(set(reports.ONE) & set(reports.TWO))
        self.assertEqual(sum(d == 4 for *_, d, p in data["menus"]), 5)
        for head, q, k, rows, sign, d, proofs in data["menus"]:
            self.assertEqual(rows[-2:], [[0, 5], [1, 423]])
            for symbols, depth, labels, table, logs in proofs:
                physical = {}
                for j, u, w, A, M in labels:
                    self.assertEqual(M, [min(reports.code(y), symbols - 1) for y in A])
                    self.assertTrue(
                        all(reports.code(y) == reports.code(y + 858) for y in A)
                    )
                    physical[j] = M
                self.assertEqual(reports.verify(physical, sign, symbols, table), logs)
                self.assertEqual(max(t for t, n in logs), depth)
                self.assertEqual(7 - symbols, depth)
