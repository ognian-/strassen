from fractions import Fraction as Q
from itertools import combinations, permutations
from unittest import TestCase

from composition.fiftyfour import _live, boxmenu, corrections
from composition.fiftyfour.common import past


class ProgramTests(TestCase):
    def test_graph(self):
        parents = [set(), set(), {0}, {1}, {1, 2}, {2, 3, 4}]
        end = {5}
        w = [8, 3, 7, 9, 10, 1]
        orders = []
        for t in permutations(range(len(w))):
            if all(t.index(i) > t.index(j) for i, p in enumerate(parents) for j in p):
                zs = [sum(w[j] for j in X) for X in _live.boundaries(parents, end, t)]
                orders.append((max(zs), dict(zip(t, zs)), t))
        m = min(q[0] for q in orders)
        for v in range(len(w)):
            for a, b in permutations(set(range(len(w))) - {v}, 2):
                allowed = [
                    d[v] for _, d, t in orders if t.index(a) < t.index(v) < t.index(b)
                ]
                h, A, *_ = _live.cut(parents, end, w, v, [a], [b])
                if allowed:
                    self.assertEqual(h, min(allowed))
                else:
                    self.assertIsNone(A)
        bad, reasons = _live.trial(parents, end, w, m - 1)
        self.assertIsNone(bad)
        self.assertTrue(_live.impossible(parents, reasons))
        good, _ = _live.trial(parents, end, w, m)
        self.assertIn(tuple(good), [t for k, _, t in orders if k == m])

    def test_actual(self):
        data = past(54, "livecuts")
        self.assertEqual(len(data["rows"]), 46)
        self.assertEqual(
            data["joint_large_small"][0][3],
            [[2595, 89], [2596, 84], [2604, 82], [2970, 78]],
        )
        self.assertEqual(data["joint_large_small"][3][3][-1], [3573, 137])
        self.assertEqual(
            past(54, "projection")["terminal_splits"],
            [[[3, 1], [2, 0]], [[4, 0], [0, 2]]],
        )

    def test_mixed(self):
        data = past(54, "corrections")
        self.assertEqual(data["distinct_shifts"], 65)
        for i, k, (l, h) in data["transitions"]:
            self.assertEqual(h - l, 1)
            for x in (l, h):
                a, v, w = Q(i, 32), Q(x, 1 << 40), Q(k, 32)
                u = 1 + v
                delta = (1 + u**2 * (u**2 - 1)) ** 2 - 1
                H = (1 + 4 * delta) ** 0.5
                d = (
                    (4 + (2 * (H + u * w) * a * v + (a * v) ** 2) / delta) ** 0.5 - 2
                ) / 20
                self.assertEqual(d < a * v / u, x == h)
        for q, (x, c) in data["two_edits"]:
            self.assertGreater(Q(c[0]), 0)
            a, v, w = Q(q[0], 32), Q(q[1], 1024), Q(q[2], 32)
            self.assertEqual([x, c], corrections.nearest(a, v, w))

    def test_physical(self):
        B = {"row": [(0, (1, 10, 6)), (0, (9, 1, 1)), (2, (0, 7, 4))]}
        for h in combinations(range(3), 2):
            expected = sorted((b, tuple(sorted(v[j] for j in h))) for b, v in B["row"])
            actual = [boxmenu.reload(B, ("row", h), i) for i in range(4)]
            self.assertEqual(actual, [*expected, None])
        prices = [0] * boxmenu.WIDTH
        prices[:5] = [3, 0, 1, 1, 0]
        M = boxmenu.antichain([1 | 2, 1 | 4 | 8, 2 | 4 | 16, 2 | 16])
        target = boxmenu.panel(M, prices)
        c = min(
            (k, sum(prices[i] for i in t), t)
            for k in range(6)
            for t in combinations(range(5), k)
            if all(any(v >> j & 1 for j in t) for v in M)
        )
        self.assertEqual(
            c, (target["minimum"], target["exceptions"], tuple(target["addresses"]))
        )

    def test_erased(self):
        data = past(54, "boxmenu")
        self.assertEqual(data["rows"][-1]["first"], data["rows"][-2]["first"])
        self.assertEqual([len(s["exceptional"][0]) for s in data["rows"][1:]], [8, 24])
        self.assertEqual(
            [s["unrestricted_first"]["minimum"] for s in data["rows"]], [4, 10, 11]
        )
        self.assertEqual(data["both"]["storage"], 4787411)
        self.assertEqual(
            [sum(a["visits"] for a in b["bills"]) for b in data["policies"]],
            [27986, 27962],
        )

    def test_cells(self):
        from composition.fiftyfour._boxes import AXES, arrays, physical, single
        from composition.fiftyfour._chart import nodes, optimum
        from composition.fiftyfour.chartprices import trees

        env = arrays()
        ts = past(54, "exteriors")
        for S, n, vetoes in ts["profiles"]:
            self.assertGreater(n, 0)
            for service, lost in zip(ts["observers"], vetoes, strict=True):
                if lost is None:
                    continue
                q, i, j, word = lost
                g = single(env, i)
                h = single(env, j)
                self.assertEqual(len(word), q)
                self.assertTrue(
                    all(g[s] == h[s] for k, s in enumerate(AXES) if not S >> k & 1)
                )
                self.assertNotEqual(
                    physical(g, word, service), physical(h, word, service)
                )
        for seed in range(5):
            w = {i: ((i * (i + seed)) % 11) for i in range(1, 32)}
            scores = [max(w[p] for p in nodes(t)[:-1]) for t in trees(31)]
            self.assertEqual(
                optimum(31, w)[:2], (min(scores), scores.count(min(scores)))
            )
        self.assertEqual(len(trees(127)), 10395)

    def test_lift(self):
        from composition.fiftyfour.ordinal import cubic_gate
        from composition.fiftythree.atlas import program
        from composition.liv_pilot.edits import base, read

        g, r, a = program(*cubic_gate())
        for u in range(6):
            for d in (0, 1, 7):
                x = base(26) | {"u": u, "d": d, "a": 9}
                v = g.run(x)
                self.assertEqual(tuple(v[j] for j in r), read(x))
                self.assertEqual(v[a[0]], u * (u - 1) ** 2 + 52 + d)
        pts = past(54, "ordinal")
        self.assertEqual(pts["probes"]["adaptive"], 12096)
        self.assertEqual(pts["rolling"][2], [2, 133, 8, 133, 8, 32])

    def test_update(self):
        from composition.fiftyfour._boxes import physical
        from composition.fiftyfour.refresh import classes
        from composition.liv_pilot.edits import base

        for key, R in past(54, "refresh")["all"].items():
            for row in R:
                h = row["h"]
                self.assertEqual(row["pre"], row["post"])
                self.assertEqual(classes(key, "u+", h), classes(key, None, h + 1))
                for op, i, j, w in row["failures"]:
                    self.assertEqual(w[0], op)
                    self.assertEqual(len(w), h + 1)
                    self.assertNotEqual(
                        physical(base(i), w, key), physical(base(j), w, key)
                    )

    def test_exterior(self):
        from composition.fiftyfour._boxes import NAMES, arrays, physical, single
        from composition.fiftyfour._chart import parts

        S = past(54, "chartprices")
        self.assertEqual(len(S["charts"]), 20)
        R = next(q for q in S["charts"] if q[0] == "joint")
        self.assertEqual(R[2][-1][0], 10395)
        self.assertEqual(len(parts(127)), 63)
        env = arrays()
        for i in (0, 9, 63, 3348, 10367):
            for a in NAMES:
                x = physical(single(env, i), [a], "signed")
                self.assertIn(len(x), (2, 14))


class DegreeTests(TestCase):
    def test_orders(self):
        from composition.fiftyfour.pivots import Filtration

        core = list("abdelnprstuy")
        c = Filtration("u")
        pool = [*core, "ae", "ay", "aee", "aey"]
        # The leading tie aee * ay == aey * ae can never pay for duuy.
        self.assertGreater(c.supply(pool)[2], c.order("duuy"))
        self.assertFalse(c.support(pool, ["duuy"]))
        self.assertTrue(c.support([*pool, "du", "uy"], ["duuy"]))
        for key in ["u", "y", "pst"]:
            order = Filtration(key)
            order.verify()
            for a, b in permutations(["aa", "l", "du", "pp", "u", "uy", "t", "s"], 2):
                self.assertEqual(order.order(a) + order.order(b), order.order(a + b))
        record = past(54, "pivots")
        self.assertEqual((record["pairs"], record["compatible"]), (2854855, 86936))
        self.assertEqual(len(record["quadratic_failures"]), 729)
        self.assertEqual(
            len(record["flag_tests"]["u"]["dduuuuuuuy"]["filters_allow"]), 10
        )
        self.assertFalse(
            any(r["filters_allow"] for r in record["flag_tests"]["pst"].values())
        )

    def test_substitution(self):
        import sympy as sp

        from composition import jones_degree as jd
        from composition.fiftyfour import mutations as mu

        names, b, identities, forms, _ = mu.relations("old")
        _, _, vals = mu.expand("old")
        vals = [x for x in jd.INPUTS if x != jd.k] + vals

        def value(poly):
            return sp.expand(
                sum(c * sp.prod(vals[i] for i in w) for w, c in poly.items())
            )

        self.assertTrue(all(value(z) == 0 for z in identities))
        for j, q in forms.items():
            self.assertEqual(sp.expand(value(q) - jd.ORIGINAL[j - 1].subs(jd.k, 0)), 0)
        self.assertEqual(len(names) + b, len(vals))
        # Independent symbolic rank of the cubic substitution on seven axes.
        _, _, g = mu.expand("cubic")
        inp = [x for x in jd.INPUTS if str(x) in "aernduy"]
        from itertools import combinations_with_replacement

        polys = [
            sp.Poly(sp.prod(ws), *inp).as_dict()
            for ws in combinations_with_replacement([1, *inp, *g], 3)
        ]
        terms = sorted({w for q in polys for w in q})
        pos = {w: i for i, w in enumerate(terms)}
        C = sp.MutableSparseMatrix(
            len(terms),
            len(polys),
            {(pos[w], j): c for j, poly in enumerate(polys) for w, c in poly.items()},
        )
        self.assertEqual(
            C.cols - len(C.rref()[1]), past(54, "mutations")["cubic"]["relations"]
        )
        self.assertTrue(
            all(
                not v["trace"][-1][1]
                for n, v in past(54, "mutations").items()
                if n != "old"
            )
        )

    def test_shears(self):
        from itertools import product

        from composition.fiftyfour.shears import best, charge

        for b in range(12):
            i, l, m = best(b, False)
            pool = []
            for a, u in product(range(b + 1), repeat=2):
                v = u * u + i * a
                z = a + u**4 - a * u * u + l + m * v
                self.assertGreaterEqual(z, 0)
                pool.append((v, z))
            widths = [
                (max(row) * (b + 4 * b * b)).bit_length()
                for row in zip(*pool, strict=True)
            ]
            self.assertEqual(charge(b, False, "shear")["bits"], widths)
        self.assertEqual(
            [charge(25, t, "shear")["height"] for t in (False, True)], [6, 9]
        )
        self.assertEqual(
            [charge(1000, True, k)["height"] for k in ("equal", "fixed", "shear")],
            [1667138, 853776, 272],
        )

    def test_transverse(self):
        t = past(54, "transverse")
        self.assertEqual(sum(v["samples"] for v in t.values()), 768)
        self.assertEqual([v[-1] for v in t["quartic"]["groups"]], [0, 0, 0, 1, 1, 1])
        self.assertEqual([v[-1] for v in t["old"]["groups"]], [1, 1, 2, 2, 2, 3])
