import json
from itertools import permutations, product
from unittest import TestCase

from composition.lvii_pilot.gln import stable as st
from composition.lvii_pilot.gln.anchors import ARCHIVE


class Filtered(TestCase):
    def test_assignment(self):
        subsets = [[j for j in range(3) if i >> j & 1] for i in range(8)]
        for adj in product(subsets, repeat=3):
            found = st.matched(adj)
            ok = any(
                all(i in a for i, a in zip(g, adj, strict=True))
                for g in permutations(range(3))
            )
            self.assertEqual(found is not None, ok)
            if found:
                self.assertEqual(sorted(found), [0, 1, 2])
                self.assertTrue(all(i in a for i, a in zip(found, adj, strict=True)))

    def test_filtration(self):
        # The free-unit seed realizes the universal lower polygon after a
        # suitable choice of lattice. Check the concrete closure algorithm.
        for h in (47, 59):
            m = st.Closure(st.s.spectrum(3), 101, h).close()
            m.certify()
            x = m.profile()
            self.assertEqual(m.length(), x["length"])
            self.assertEqual(x["depth"], max(m.individual()[0]))
            for col in m.cols:
                self.assertEqual(col, m.change(m.change(col, out=True), out=False))
            if h == 47:
                first = x
            else:
                self.assertEqual(x, first)

    def test_hulls(self):
        for p in (2, 3, 101):
            J = [
                [int(i == j) + int(i == j + 1) for j in range(st.N)]
                for i in range(st.N)
            ]
            T = st.dual_operator(J, p)
            for i in (0, 11, 14, 15, 19):
                v = [int(j == i) for j in range(st.N)]
                A = st.primal_hull(J, [v], p)
                U = st.perp(A, p)
                self.assertEqual(st.dual_hull(T, U, p), U)
                self.assertEqual(st.perp(U, p), A)
                self.assertEqual(len(U) + len(A), st.N)

    def test_too_shallow(self):
        m = st.Closure(st.s.prior(-3, 2), 2, 8)
        with self.assertRaises(ArithmeticError):
            m.close()

    def test_receipt(self):
        data = json.loads((ARCHIVE / "gln_stable.json").read_text())
        cases = {(x["p"], x["t"]): x for x in data["cases"]}
        self.assertEqual(len(data["labels"]), 20)

        def evaluate(p, t, h):
            saved = cases[p, t]
            self.assertEqual(saved["seed_power"], h)
            for x in [saved["initial"], *saved.get("classes", [])]:
                self.assertEqual(sum(x["exponents"]), x["length"])
                self.assertEqual(max(x["exponents"]), x["depth"])
            initial = saved["initial"]
            if t < 0:
                rep = saved["representative"].copy()
                check = rep.pop("check")
                self.assertEqual(sum(rep["exponents"]), saved["minimum"])
                self.assertEqual(max(rep["exponents"]), saved["least_depth"])
                budget = saved["budgets"]
                self.assertEqual(budget["feasible"][0]["shifts"], [0] * st.N)
                self.assertTrue(budget["infeasible"])
                return st.brief(initial, h, budget, rep, check)

            cc = [x.copy() for x in saved["classes"]]
            self.assertEqual(len(cc), 13 if p == 2 else 1)
            price = {2: 1698, 3: 1330, 101: 1096}[p]
            for i, x in enumerate(cc):
                self.assertEqual(x["check"]["whole_slack"], 0)
                self.assertEqual(x["length"], saved["minimum"])
                self.assertEqual(sum(x["prices"]), price)
                for j in x["neighbours"]:
                    self.assertIn(i, cc[j]["neighbours"])
                self.assertEqual(
                    sorted(x.pop("minimum_sum_assignment")), list(range(20))
                )
                best = x.pop("individual_minimized")
                self.assertEqual(len(best), (14 if i == 12 else 8) if p == 2 else 20)
            seen, todo = set(), {0}
            while todo:
                j = todo.pop()
                seen.add(j)
                todo.update(set(cc[j]["neighbours"]) - seen)
            self.assertEqual(len(seen), len(cc))
            model = {k: saved[k] for k in ("minimum", "descent")}
            return st.finish(dict(model, classes=cc), initial, h)

        self.assertEqual(st.build(evaluate), data)

    def test_shared_budget(self):
        data = json.loads((ARCHIVE / "gln_stable.json").read_text())
        i = data["labels"].index
        left = [i(s) for s in ("024", "025", "035", "135", "134", "124")]
        right = [i(s) for s in ("013", "014", "015", "345", "235", "234")]
        rest = set(range(20)).difference(left, right)
        cc = next(v for v in data["cases"] if (v["p"], v["t"]) == (2, 3))["classes"]
        base = [min(w["prices"][j] for w in cc) for j in range(20)]
        self.assertEqual([base[j] for j in left], [44, 38, 28, 38, 44, 22])
        self.assertEqual([base[j] for j in right], [112] * 6)
        tight = cc[0]["cross_minimizers_by_column"]
        for a, b in product(left, right):
            self.assertIn(a, tight[b])
            self.assertIn(b, tight[a])
            self.assertNotIn(b, tight[b])
        self.assertEqual(set(cc[-1]["individual_minimized"]), rest.union(left))
        for k, w in enumerate(cc):
            self.assertEqual(
                w["neighbours"], [r for r in (k - 1, k + 1) if 0 <= r <= 12]
            )
            for j in range(20):
                expected = 12 - k if j in left else k if j in right else 0
                self.assertEqual(w["prices"][j] - base[j], expected)
        for a, b in product(range(13), repeat=2):
            feasible = any(12 - k <= a and k <= b for k in range(13))
            self.assertEqual(feasible, a + b >= 12)
