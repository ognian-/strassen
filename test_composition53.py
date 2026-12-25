"""Independent witnesses, physical schedules and exact arithmetic for LIII."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from functools import reduce
from itertools import combinations, pairwise, product
from math import comb
from operator import xor

from composition.campaign53 import ARCHIVE, PANELS, run
from composition.fiftythree.common import old, past
from test_composition49 import target, tensor
from test_composition52 import outer


def saved(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


def pressure(seq):
    # First and last occurrence, independent of the prefix union code.
    first, last = {}, {}
    for i, m in enumerate(seq):
        while m:
            x = m & -m
            first.setdefault(x, i)
            last[x] = i
            m ^= x
    a = [0] * (len(seq) + 1)
    for x, i in first.items():
        a[i + 1] += 1
        a[last[x] + 1] -= 1
    for i in range(len(seq)):
        a[i + 1] += a[i]
    return a


class Campaign53(unittest.TestCase):
    def test_inventory(self):
        from composition.campaign53 import ORDER, REQUIRES
        from composition.fiftythree._compare import MEASURED, compare

        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        self.assertEqual(len(PANELS), 124)
        self.assertCountEqual(PANELS, ORDER)
        for panel, deps in REQUIRES.items():
            for dep in deps:
                self.assertLess(ORDER.index(dep), ORDER.index(panel))
        repeat = ARCHIVE.with_name("campaign53_repeat")
        self.assertEqual(set(MEASURED), {p.stem for p in repeat.glob("*.json")})
        self.assertEqual(compare(repeat, measured=True), 5)
        for k in PANELS:
            self.assertTrue(saved(k))
        with self.assertRaises(ValueError):
            run("unlisted", {})

    def test_evidence_register(self):
        import re

        from composition.frontier import ROOT, ROW, check_disclosure, identifiers

        report = ROOT / "campaign53.md"
        check_disclosure(report)
        before = identifiers(ROOT / "campaign53_plan.md")
        self.assertEqual(len(before), 52)
        for doc in (report, ROOT / "campaign54_plan.md"):
            additions = set() if doc == report else {"hodge", "primegame"}
            self.assertEqual(before | additions, identifiers(doc))
            seen = set()
            linked = set()
            for line in doc.read_text().splitlines():
                match = ROW.fullmatch(line)
                if match is None or match[1] not in before:
                    continue
                paths = re.findall(r"\]\(([^)#]+)", line)
                panels = re.findall(r"\.\./artifacts/campaign53/(\w+)\.json", line)
                self.assertTrue(panels, match[1])
                self.assertTrue(any(p.endswith(".md") for p in paths), match[1])
                for path in paths:
                    self.assertTrue((ROOT / path).is_file(), path)
                linked.update(panels)
                seen.add(match[1])
            self.assertEqual(linked, set(PANELS))
            self.assertEqual(seen, before)

    def test_provenance(self):
        from composition.fiftythree.lineage import build

        d = saved("lineage")
        self.assertEqual(sum(r[-1] for r in d["stars"]), 258248)
        stages, paths = d["stages"]
        tracers = stages[-1][1]
        for a, b, fees, trees in paths:
            self.assertEqual(fees, [[3, 3, 5, 4][2 * a + b]] * 3)
            self.assertEqual(len(trees), 4)
            for tree in trees:
                terms = {1 << i: r[:] for i, r in enumerate(tracers)}
                for s, t, j, _ in tree:
                    x = terms.pop(s)
                    y = terms.pop(t)
                    self.assertEqual([u for u in range(3) if x[u] != y[u]], [j])
                    x[j] ^= y[j]
                    terms[s | t] = x
                self.assertEqual(terms[15], [16, 45, 4394767])
                self.assertEqual(terms[16], tracers[-1])
        E = [(0, 0), (0, 1), (1, 1), (1, 0)]
        T, M, W = build(E)
        self.assertEqual(tensor((32, 2, 3), T), target((32, 2, 3)))
        self.assertEqual([m.bit_count() for _, m in W], [10, 1, 1, 10])
        self.assertEqual(len(M), 4)

    def test_loads(self):
        d = saved("barriers")
        for p, A, _, small, lo, hi, overrides in d["orders"]:
            for i, seq in enumerate((small[-1], hi[-1])):
                actual = overrides[i][-1] if overrides else seq
                self.assertEqual(sorted(actual), sorted(seq))
                self.assertEqual(len(actual), [232, 224, 220][p] * 4**i)
                self.assertEqual(max(pressure(actual)), [14, 22][i])
            self.assertEqual(lo[0][0][:3], [21, 0, 174881])
        self.assertEqual(d["width"][0][-1][0], 6)
        for fee, (cap, lo, hi, k, p, w, calls, seq) in d["spills"]:
            a = pressure(seq)
            self.assertEqual(lo[0], hi[0])
            self.assertEqual(
                hi[0], sum(max(0, a[i + h] - cap) for i in calls for h in range(2))
            )
            self.assertLessEqual(hi[0], fee)
            self.assertEqual(max(a), hi[1])
        for lo, hi in d["splits"][1:]:
            self.assertLessEqual(lo[1], hi[1])
            self.assertLessEqual(max(pressure(hi[-1])), hi[0])
            self.assertEqual(len(hi[-1]), 220 + hi[1])
        self.assertEqual(d["splits"][0][0][1], None)

    def test_copy_and_batch_schedules(self):
        d = saved("barriers")
        calls, control = d["tariff_control"]
        self.assertCountEqual(control, d["orders"][2][3][-1])
        a = pressure(control)
        self.assertEqual(max(a), 14)
        for fixed, (c, *_) in d["spills"]:
            self.assertEqual(
                fixed, sum(max(0, a[i + j] - c) for i in calls for j in range(2))
            )
        for k, records in enumerate(d["exact"]):
            local = d["orders"][k][1]
            self.assertEqual([x[2] for x in records], [None, 5, 5, 3, 3, 2, 2, 1, 1, 0])
            for c, weak, price, log, schedule in records[1:]:
                bill = 0
                stock = [v << (12 * i) for i, parts in enumerate(local) for v in parts]
                for i, j, z in d["graph"]:
                    w = [768, 49, 3123][z]
                    x = w << (12 * i)
                    y = w << (12 * j)
                    if (x | y) in schedule:
                        stock.append(x | y)
                    else:
                        bill += 1
                        stock.extend([x, y])
                self.assertEqual(bill, price)
                self.assertCountEqual(stock, schedule)
                self.assertLessEqual(max(pressure(schedule)), c)
                if c == 9:
                    self.assertEqual(weak, 2)
                    self.assertEqual(log["all"], [[7321, 7083, 7209][k], None])
                    self.assertIsNone(log["free_idle"][1])
                    self.assertGreater(log["free_idle"][0], log["all"][0])
                else:
                    self.assertEqual(price, weak)
        t = d["twice"]
        self.assertEqual(len(t["scores"]), 48)
        self.assertEqual(len(t["pairs"]), 384)
        for *_, both, x, y in t["pairs"]:
            self.assertLessEqual(min(x, y), both)
        self.assertEqual(t["small"][0], [0, 15])
        self.assertEqual(t["large"][0][0][:3], [22, 0, 175201])
        for k, n, bill, seq in t["upper"]:
            self.assertCountEqual(seq, d["orders"][k][3 if n == 1 else 5][-1])
            h = pressure(seq)
            self.assertEqual(
                max(max(h[i] + 2, h[i + 1] + 1) for i in range(0, len(seq), 2)), bill
            )
            self.assertEqual(bill, [15, 23][n - 1] + (k == 0))

    def test_phases(self):
        d = saved("frequencies")
        for name in ("path", "cycle"):
            G, low, high, M, _V, Z = d[name]
            self.assertEqual(len(Z), 684)
            self.assertEqual(max(pressure(Z)), high[0])
            self.assertLessEqual(low[0], high[0])
            self.assertEqual(len(M), len(G))
        self.assertEqual(
            d["ramps"][4][2:], [[28, 480, 0, 1, 33, 8], [28, 480, 1, 0, 31, 8]]
        )

    def test_completed_lift(self):
        d = saved("lift")
        self.assertEqual(d["unique"], 242172)
        self.assertEqual(d["costs"][0], [34, 1])
        self.assertEqual(d["quotient"][-2:], [28, 8649])
        self.assertEqual(sum(n for k, n in d["costs"]), d["unique"])
        self.assertEqual(sum(k * 28 for _, k, *_ in d["types"]), d["unique"])
        for j, (p, h, _, i, w, q, U) in enumerate(d["spaces"]):
            self.assertEqual(sum(h), p)
            self.assertEqual(w, 0)
            self.assertEqual(old("split")["types"][i][0], j)
            self.assertEqual(q, d["target"][4])
            for i in range(9):
                self.assertEqual(
                    reduce(xor, (outer(y, z) for x, y, z in U if x >> i & 1), 0),
                    d["target"][i],
                )
            self.assertEqual([t[0] for t in U[-3:]], [16] * 3)

    def test_degree_certificates(self):
        for cert in saved("degree")["obstructions"]:
            V = cert["points"]
            d, h = cert["degree"], cert["h"]
            n = len(V[0])
            self.assertEqual(len(V), n + {2: 8, 3: 5}[d])
            mass = 0
            for b, w, t in cert["cones"]:
                self.assertEqual(len(set(b)), n)
                self.assertGreater(w, 0)
                for i, u in enumerate(V):
                    dot = sum(z * y for z, y in zip(t, u, strict=True))
                    self.assertLessEqual(dot, w)
                    if i in b:
                        self.assertEqual(dot, w)
                mass += w
            self.assertEqual(Q(mass, d**n), Q(cert["volume"]))
            self.assertGreater(mass, d ** (n + h - 1))
            self.assertLessEqual(mass, d ** (n + h))
            self.assertEqual(
                cert["checked"], comb(n + d * max(map(len, cert["allowed"])), n) - n - 1
            )
        self.assertEqual(len(saved("degree")["obstructions"][0]["allowed"]), 6)

    def test_jones_slices(self):
        import sympy as sp

        from composition import jones_degree as jd
        from composition.fiftythree.atlas import cubic, quadratic, quartic

        d = saved("degree")
        a, u, y = jd.a, jd.u, jd.y
        t = 4 * jd.d * (u + jd.d)
        tail = sp.sympify(d["overlap"]["tail"])
        for h in (2, 3, 4):
            w = u**4 * t
            if h == 2:
                got = w * w - t * t + 1
            elif h == 3:
                got = (w + t) * (w + t - 2 * t) + 1
            else:
                got = (u**8 - 1) * t**2 + 1
            self.assertEqual(sp.expand(tail - got), 0)
        self.assertEqual(
            sp.expand(
                jd.ORIGINAL[10].subs({u: 0, jd.d: 0, jd.x: 0})
                - ((a * a - 1) * jd.n**2 + 1)
            ),
            0,
        )
        for f, g, L in d["overlap"]["cubic"]:
            self.assertEqual(
                set(map(tuple, L)),
                {
                    (i, j, m, i * g + j * f + m)
                    for i, j, m in product(range(4), repeat=3)
                    if i + j + m <= 3 and i * g + j * f + m >= 12
                },
            )
        for cert in d["core"]:
            D = cert["degree"]
            m = len(cert["letters"])
            self.assertEqual(sum(f[1] for f in cert["cones"]), Q(cert["volume"]) * D**m)
            if D == 2:
                self.assertEqual(
                    (cert["checked"], cert["allowed"]), (comb(73, 10) - 1, [])
                )
            else:
                self.assertEqual(max(map(len, cert["allowed"])), 3)
                self.assertEqual(cert["checked"], comb(15, 6) - 7)
            for I, w, t in cert["cones"]:
                V = sp.Matrix(cert["points"])
                self.assertEqual(abs(V[I, :].det()), w)
                self.assertTrue(all(v <= w for v in V * sp.Matrix(t)))
        for result, constructor in zip(
            d["overlap"]["ranks"], (quadratic, cubic, quartic), strict=True
        ):
            F, _ = constructor()
            shots = []
            for keep, override in [("du", {y: u + jd.d}), ("abelnprsty", {})]:
                # Project a fully expanded coordinate onto monomials of degree
                # at least two by removing its value and differential at zero.
                z = {s: 0 for s in jd.INPUTS if str(s) not in keep}
                z.update(override)
                R = {}
                for x, b in F.items():
                    R[x] = b.xreplace(R)
                ex = [sp.expand(v.xreplace(z)) for v in R.values()]
                zero = {s: 0 for s in jd.INPUTS}
                ex = [
                    v
                    - v.xreplace(zero)
                    - sum(s * sp.diff(v, s).xreplace(zero) for s in jd.INPUTS)
                    for v in ex
                ]
                # Independent rational probes certify the lower ranks. The
                # generated intersection rows must be in both sampled spans.
                rows = []
                from random import Random

                rng = Random(353 + len(keep))
                for _ in range(20):
                    z = {s: rng.randrange(1, 20) for s in jd.INPUTS}
                    rows.append([w.xreplace(z) for w in ex])
                shots.append(sp.Matrix(rows))
            A, B = shots
            self.assertEqual(
                [A.rank(), B.rank(), A.col_join(B).rank()], result["ranks"]
            )
            C = sp.Matrix(result["common"])
            self.assertEqual(C.rows, A.rank() + B.rank() - A.col_join(B).rank())
            if C.rows:
                self.assertEqual(C.rank(), C.rows)
                for Y in shots:
                    self.assertEqual(Y.col_join(C).rank(), Y.rank())

    def test_jones_sign(self):
        from math import isqrt

        import sympy as sp

        from composition import jones_degree as jd
        from composition.fiftythree.atlas import quadratic
        from composition.fiftythree.degree import shift_price

        d = saved("degree")["sign_cost"]
        fixed = [s for s in quadratic()[0] if str(s) in d["fixed"]]
        self.assertEqual(len(fixed), 12)
        # Reconstruct the changed terms with independent symbols for the two shifts.
        p, q = sp.symbols("alpha beta")
        g, readings = quadratic()
        _, _, U, T, _, _, _, _, _, V, W, H, _, _, _ = g
        self.assertEqual(set(g) - set(fixed), {V, W, H})
        env = {str(s): s for s in g} | {"alpha": p, "mu": q}

        def unpack(f):
            return sp.sympify(f.replace("lambda", "alpha"), locals=env)

        inst = {}
        for v in fixed:
            inst[v] = g[v].xreplace(inst)
        inst[V] = unpack(d["new"][0]).xreplace(inst)
        inst[W] = unpack(d["new"][1]).xreplace(inst)
        self.assertEqual(
            sp.expand(unpack(d["readout"]).xreplace(inst) - jd.ORIGINAL[10]), 0
        )
        self.assertEqual(
            sp.expand(inst[W] - (g[W] - g[H] + p * T + q * V).xreplace(inst)), 0
        )
        self.assertEqual(inst[V], inst[U] * inst[T])
        self.assertFalse(
            any(f.has(H, V, W) for i, f in enumerate(readings, 1) if i != 11)
        )
        for B, exact, real, exact0, real0 in d["grid"]:
            self.assertEqual(exact, shift_price(B))
            self.assertEqual(real, shift_price(B, real=True))
            self.assertEqual(exact0, shift_price(B, constant=True))
            self.assertEqual(real0, shift_price(B, constant=True, real=True))
            # The continuous inequality is checked at the vertex of t^2+(q-B)t+B+p.
            for c, has_v in [(real, True), (real0, False)]:

                def ok(h, b=B, v=has_v):
                    return max(b - h * v, 0) ** 2 <= 4 * (b + h)

                self.assertTrue(ok(c))
                if c:
                    self.assertFalse(ok(c - 1))
        for B in [*range(500), 1000, 10**6]:
            numerators = [(B * (u * u - 1) - u**4, u * u) for u in range(isqrt(B) + 2)]
            for constant in [True, False]:
                cost = max(
                    [0]
                    + [
                        (n + (0 if constant else z)) // (1 if constant else 1 + z)
                        for n, z in numerators
                    ]
                )
                self.assertEqual(shift_price(B, constant=constant), cost)
        self.assertEqual([shift_price(5, real=h) for h in (False, True)], [0, 1])
        self.assertEqual(shift_price(1000), 912)
        self.assertEqual(shift_price(1000, constant=True), 248744)
        with self.assertRaises(ValueError):
            shift_price(-1)

    def test_jones_elimination(self):
        rows = saved("degree")["elimination"]
        self.assertEqual(
            {(r["k"], r["j"]) for r in rows}, set(product([1, 2], [1, 2, 3]))
        )
        # Sample the full arrangement of rational powers, including isolated ties.
        for r in rows:
            k, j = r["k"], r["j"]
            N = 11 - 4 // k
            self.assertEqual(r["degrees"], [5, 6 - k, N])

            def order(term, v, k=k, j=j):
                q, i, s = term
                return q + i * v + s * (Q(-2, k) + (1 - j * (1 - v)) / 2)

            terms = [t for t in product(range(6), repeat=3) if sum(t) <= 5]
            self.assertEqual(len(terms), r["terms"])
            # Root denominators are bounded by twice the largest slope difference.
            a, b = 1 - Q(1, j), Q(3, 4)
            points = {a, b}
            slopes = [2 * i + j * s for _, i, s in terms] + [8]
            for den in range(1, max(slopes) - min(slopes) + 1):
                points.update(x for n in range(den + 1) if a < (x := Q(n, den)) <= b)
            grid = (points - {a}) | {(u + v) / 2 for u, v in pairwise(sorted(points))}
            balances, ties = set(), set()
            for v in grid:
                target = 2 + 4 * v
                high = [order(t, v) for t in terms if order(t, v) > target]
                self.assertEqual(len(high), len(set(high)))
                eq = [t for t in terms if order(t, v) == target]
                for q, i, s in eq:
                    exponent = q - (4 - i) * (1 + Q(10 - N, j))
                    self.assertLess(exponent, 0)
                    self.assertGreater(4 - i, j * (s + 1))
                    balances.add(((q, i, s), v, exponent))
                ties.update((x, y, v) for x, y in combinations(eq, 2))
            self.assertEqual(
                balances, {(tuple(t), Q(v), Q(e)) for t, v, e in r["balances"]}
            )
            self.assertEqual(
                ties, {(tuple(f), tuple(g), Q(v)) for f, g, v in r["ties"]}
            )

    def test_projection_degree_five(self):
        import sympy as sp

        from composition import jones_degree as jd

        data = saved("degree")["projection"]
        a, y = jd.a, jd.y
        A, B, C = sp.symbols("alpha gamma delta")
        axes = [a, y, jd.r, A, B, C]
        symbols = {str(v): v for v in axes}
        point = {"a": a, "e": a + A, "r": jd.r, "y": y, "d": y + B, "u": y + C}
        rows = jd.constraints(tuple(point.get(str(v), 0) for v in jd.INPUTS))
        for i, expr in zip((5, 7, 11), data["equations"], strict=True):
            self.assertEqual(
                sp.expand(sp.sympify(expr, locals=symbols) - rows[i - 1]), 0
            )
        for k, f, leading in zip(
            data["module_spans"], (rows[4], rows[10]), (a**6, 16 * y**12), strict=True
        ):
            self.assertGreater(k, data["budget"])
            self.assertEqual(sp.Poly(f, *axes).total_degree(), k)
            self.assertLess(sp.Poly(f - leading, a, y).total_degree(), k)
        h, j = data["product"]
        self.assertEqual(
            [list(map(Q, z)) for z in data["growth"]],
            [[Q(-5, 2), 2, Q(-5, 2) * h + 2 * j], [1, -1, h - j]],
        )
        self.assertTrue(all(Q(g[-1]) < 0 for g in data["growth"]))

    def test_monomials(self):
        d = saved("monomials")
        self.assertEqual([r["optimal"] for r in d["frontier"]], [21, 9, 5, 4, 3, 2, 1])
        for r in d["frontier"]:
            recipes = dict(r["witness"])
            target = {u for u in d["terms"] if len(u) > r["bound"]}
            self.assertEqual(set(recipes), target | set(r["selected"]))
            for w, g in recipes.items():
                self.assertLessEqual(len(g), r["bound"])
                self.assertEqual(sorted("".join(g)), list(w))
                self.assertTrue(all(len(x) == 1 or x in r["selected"] for x in g))

    def test_atlas_ports(self):
        from string import ascii_lowercase

        from composition.residuals import constraints

        d = saved("atlas")
        self.assertEqual(
            [len(d["nodes"]), d["inventory"][-1][:3]], [179, [13922, 917, 420]]
        )
        for i, op, *p in d["nodes"]:
            ancestry = set(p[-1])
            expected = {i}
            if op != "load":
                self.assertEqual(len(p), 3)
                for u in p[:2]:
                    expected.update(d["nodes"][u][-1])
            self.assertEqual(ancestry, expected)
        for t in (range(26), [i % 4 for i in range(26)]):
            q = constraints(t)
            goal = (*q, (t[10] + 2) * (1 - sum(x * x for x in q)))
            for (raw, compact), want in zip(d["occurrences"], goal, strict=True):
                for L in (raw, [(v, w) for w, v in compact.items()]):
                    s = 0
                    for a, w in L:
                        for c in w:
                            a *= t[ascii_lowercase.index(c)]
                        s += a
                    self.assertEqual(s, want)
        self.assertEqual(
            [r[1]["shared"] for r in d["programs"][:4]], [120, 150, 121, 122]
        )
        for name, count, bits, length in [
            ("D2", 16, 4480, 22),
            ("quadratic", 15, 5207, 30),
            ("quartic", 4, 4465, 2105353),
            ("D3", 7, 4287, 13),
            ("cubic", 6, 4477, 9),
        ]:
            program = next(r for r in d["programs"] if r[0] == name)
            self.assertEqual(len(program[2]), count)
            first, second = program[3][:2]
            self.assertEqual(second[0][2], bits)
            self.assertEqual(first[2][0][:2], ["a", length])
            self.assertEqual(
                [
                    len(x[3])
                    for x in saved("horizons")["jets"]
                    if str(x[0]) in {name, name.removeprefix("D")}
                ],
                [count] * 3,
            )

    def test_curve_and_box(self):
        d = saved("coordination")
        for field, goals in (("integer", [4, 6, 9]), ("small", [4, 6, 9, 10])):
            self.assertEqual([p[0] for p in d[field][0][-1]], goals)
            for _, k, c, exceptions in d[field][1][-1]:
                self.assertEqual(c, sum(comb(25, i) for i in range(1, k)))
                self.assertEqual(exceptions, [])
        x = saved("horizons")
        a, b = x["charts"]["chord"], x["charts"]["transport"]
        self.assertLess(Q(a[1], a[2]), Q(b[0], b[2]))
        self.assertEqual([v[2:][:2] for v in x["readings"]["mask"]], [[1, 0], [2, 1]])
        self.assertEqual(list(map(len, x["readings"]["signs"][1][1])), [1, 1, 11, 19])
        for i, w, p, z in x["jets"]:
            self.assertEqual(len(p), 7 + 2 * len(w))
            self.assertTrue(p[-1])
            self.assertEqual(p, next(q[2] for q in x["jets"] if w == q[1]))

    def test_erasure_prices(self):
        d = saved("erasures")
        a, b = d["records"]
        self.assertEqual(d["boxes"], 2092)
        self.assertEqual([a["groups"], b["groups"]], [6144, 4233])
        self.assertEqual(len(b["exceptional"]), 1)
        for t in (a, b):
            for q in t["policies"]:
                m = q["menu"]
                picked = sum(1 << j for j in m["first"][0])
                self.assertEqual(picked.bit_count(), m["minimum"])
                self.assertTrue(all(x & picked for x in m["obligations"]))
                self.assertEqual(
                    q["public"] + q["selection"] + q["install"], q["transmitted"]
                )
                self.assertEqual(q["visits"] * t["rawBits"], q["raw"])
        self.assertEqual(min(c[1] for c in b["classes"]), 24)
        self.assertEqual(min(c[2] for c in b["classes"]), 10)
        self.assertEqual([r["transmitted"] for r in b["policies"]], [46011, 45989])

    def test_deficit_and_minima(self):
        from composition.collatz_fractal import peak, walk, word
        from composition.fiftythree.minimum import advance, floor_at, potential

        for H in range(3, 14):
            costs = []
            for x in range(1, 1000):
                d = x
                t = 0
                for _ in range(H):
                    t += d % 2
                    d = advance(d)
                if d:
                    costs.append(3**t * (d + 1))
                    self.assertGreaterEqual(27**t * potential(d), 3**H * potential(x))
            self.assertEqual(min(costs), floor_at(H))
        d = saved("minimum")
        self.assertEqual([x[1] for x in d["shortest"]], [5, 5, 8, 14, 8, 5])
        self.assertEqual(d["small"][-1][3:5], [2270, 4902])
        for r in [d["negative"], d["minimum"]]:
            u, v, n = int(r["u"]), int(r["v"]), r["deadline"]
            X = walk(u, n)
            self.assertEqual(u - v, 17)
            self.assertEqual(peak(word(X)), 70 + Q(r["gap"]))
            self.assertEqual(X[-1], walk(v, n)[-1])
            # Translation-free replay of every surviving incoming range.
            hits = [
                i
                for i in range(1, r.get("limit", 16) + 1)
                if walk(v - i, n)[-1] == X[-1]
            ]
            self.assertEqual(hits, r.get("smaller", []))
        self.assertLess(Q(r["gap"]), Q(5, 10**62))
        self.assertEqual(r["limit"], 64)
        p = r["proof"]
        self.assertEqual(
            [len(p["set"]), p["tested"], len(p["passed"])], [197, 10196, 76]
        )
        self.assertEqual(max(Q(3) ** (t - r["k"]) * (z + 1) for t, z in p["passed"]), 6)

    def test_reverse_pruning(self):
        # A second traversal, grouping all final zeros and using an offset
        # residue instead of an endpoint. Recount even the unpruned prefixes.
        from bisect import bisect_left

        from composition.collatz_fractal import offset, walk, word

        X, Y = walk(227, 8), walk(192, 8)
        self.assertEqual(X[-1], Y[-1])
        self.assertEqual([X[2], Y[2]], [(512, 2), (48, 0)])
        self.assertGreater(X[2][0] - 9 * Y[2][0], 2**6)

        def replay(C, H, k, proof):
            m, a = len(C), sum(C)
            bound = 128 if k or m > 1000 else 48
            test = Q(bound + 1, 3**k) * Q(3 * bound + 2, 2 * bound + 2) ** H
            self.assertEqual(-(-test // 1), int(proof["threshold"]))
            target = 3**a * int(proof["threshold"])
            cut = [-(-target // 3**j) for j in range(m + 1)]
            powers = [1 << j for j in range(m + 1)]
            cap = [3**j - powers[j] for j in range(m + 1)]
            total = 0
            todo = [(m, 0, offset(C) - 3**a)]
            while todo:
                n, h, rho = todo.pop()
                floor = rho + cut[h]
                if floor <= 0:
                    self.fail("An all-zero prefix attains the upper threshold")
                if floor > cap[n]:
                    continue
                first = bisect_left(cap, floor)
                total += n - first + 1
                residue = rho % 3
                if residue:
                    j = n - 1 - ((n - residue) % 2)
                    for i in range(j, first - 2, -2):
                        todo.append((i, h + 1, (rho - powers[i]) // 3))
            self.assertEqual(total, sum(x[1] for x in proof["large"]["depths"]))

        d = saved("minimum")
        for _, _, _, H, n, u, _, p in d["small"]:
            self.assertEqual(p["passed"], [])
            replay(word(walk(int(u), n))[H:], H, 0, p)
        r = d["minimum"]
        replay(tuple(map(int, r["other"])), r["H"], 6, r["proof"])

    def test_budget_and_two_ends(self):
        from composition.collatz_fractal import offset
        from composition.fiftythree.streaming import Index, reverse

        idx = [Index(i) for i in (512, 1024, 8192, 65536)]
        for n in range(1, 10):
            records = {}
            for w in product((0, 1), repeat=n):
                z = offset(w)
                key = sum(w), z % 3 ** sum(w)
                records[key] = max(z, records.get(key, -1))
            for (s, r), z in records.items():
                for tab in idx:
                    self.assertEqual(reverse(n, s, r, tab)[0], z)
        d = saved("streaming")
        self.assertEqual(sum(r[2]["d7states"] for r in d["records"]), 525493)
        p = saved("itineraries")
        self.assertEqual(sum(x["events"] for x in p["events"].values()), 48834)
        for m, t, rows, (_, c, _) in p["reports"]:
            self.assertEqual(c["totalBits"], 149232)
            for i, _, _, fr in rows:
                self.assertEqual(fr[-1][:2], [max(0, i - 3), 0])
                for a, b, w in fr[:-1]:
                    key, x, y, one, two = w
                    self.assertNotEqual(one, two)
                    self.assertEqual(x[:a], y[:a])
                    self.assertEqual(
                        b,
                        m
                        * next(
                            i
                            for i, (l, r) in enumerate(zip(x[::-1], y[::-1]))
                            if l != r
                        )
                        + 1,
                    )
        for k, r in p["coords"]:
            self.assertEqual([a[1] for a in r], [2 ** (k - 1)] * k + [1])

    def test_clocks_and_disks(self):
        d = saved("clockpaths")
        self.assertEqual(d["ordinary"][0]["interior"], 23535)
        self.assertEqual(d["chains"][-1][1]["segments"], 7939673668)
        m = saved("disks")
        final = Counter()
        for window, name, count, edges, tot, records, sm in m["records"]:
            self.assertEqual(count >= len(edges), True)
            for i, t in enumerate(tot):
                self.assertEqual(sum(t.values()), len(records) * 4**i)
                for x, y, status, seq, micro in records:
                    self.assertEqual(len(seq[i][2]), 4**i)
            final.update(tot[-1])
        self.assertEqual(
            final,
            {"cycle": 455, "zero": 240, "half": 116, "cutoff": 832, "unresolved": 6421},
        )

    def test_strip_enclosures(self):
        import mpmath as mp

        from composition.collatz_portraits import image

        d = saved("strips")
        with mp.workdps(55):
            for name, G, des in d["records"]:
                self.assertLess(des[0][2]["bound"], des[1][1]["bound"])
                H = {"": (mp.mpf(4), mp.mpf(6))}
                for layer in G:
                    for w, l, r, lo, hi in layer:
                        a = mp.mpf(l) / d["coordinateScale"]
                        b = mp.mpf(r) / d["coordinateScale"]
                        c, e = sorted(image(x, name, mp).real for x in (a, b))
                        self.assertLess(c, H[w[1:]][0])
                        self.assertGreater(e, H[w[1:]][1])
                        slopes = [
                            abs(mp.diff(lambda v, name=name: image(v, name, mp), x))
                            * 10**8
                            for x in (a, b, (a + b) / 2)
                        ]
                        self.assertTrue(all(lo < v < hi for v in slopes))
                        H[w] = a, b
            fine = d["fine"]
            self.assertEqual(
                (fine["qScale"], fine["memory"], fine["rounds"]), (8192, 6, 320)
            )
            for name, limit, inner, outer_bound in fine["rows"]:
                layer = next(g[-1] for kind, g, _ in d["records"] if name == kind)
                for is_inner, r in [(True, inner), (False, outer_bound)]:
                    q = Q(r["ratio"])
                    z = mp.mpf(q.numerator) / q.denominator
                    weights = r["weights"]
                    self.assertEqual(len(weights), 128)
                    test = [
                        mp.log(z / w)
                        / mp.log(mp.mpf(node[4 if is_inner else 3]) / 10**8)
                        for w, node in zip(weights, layer, strict=True)
                    ]
                    self.assertEqual((min if is_inner else max)(test), test[r["edge"]])
                    self.assertEqual(
                        int(
                            (mp.floor if is_inner else mp.ceil)(test[r["edge"]] * 10**8)
                        ),
                        r["bound"],
                    )
                    self.assertLess(r["location"][0], 64)
                    self.assertLess(r["location"][1], 8192 * (limit - 1) + 1)
            for guard in (70, 94):
                a, b = [r for r in fine["rows"] if r[1] == guard]
                self.assertEqual([a[0], b[0]], ["F", "Fc"])
                self.assertLess(a[3]["bound"], b[2]["bound"])

    def test_triage_sequences(self):
        from itertools import permutations

        d = saved("reroute")
        self.assertEqual(d["count"], 0)
        self.assertEqual(d["test"]["tests"], d["test"]["two"] + d["test"]["impossible"])
        r = d["examples"][0]
        self.assertEqual(len(r["targets"]), 12)
        counts = Counter()
        for v in permutations([3, 4, 5]):
            for h in r["targets"]:
                p = r["starts"][0] + list(v)
                active = set(range(6))
                cycles = 0
                while active:
                    j = min(active)
                    cycles += 1
                    while j in active:
                        active.remove(j)
                        j = p.index(h[j])
                counts[6 - cycles] += 1
        self.assertEqual(counts, {3: 12, 4: 36, 5: 24})
        p = saved("addresses")
        only = [q for q in p["winners"] if len(q[1]) <= 3]
        self.assertEqual(only, [[47, [13, 14, 29], 1717734, [1, 1]]])
        self.assertEqual(len({x[2] for x in p["winners"]}), 49)
        self.assertEqual(saved("reroot")["first"]["back"][0], 4)
        for row in saved("releases"):
            self.assertEqual(len(row["margins"]), 24)
            for i, totals in enumerate(row["populations"]):
                v = Counter(dict(totals))
                self.assertEqual(
                    row["goals"][i],
                    min(v[1] + v[3], v[2] + v[3], (v[1] + v[2] + v[3]) // 2) // 4,
                )
                for k in range(4):
                    self.assertEqual(
                        sum(
                            m for x, y, j, t, m in row["plan"] if j == k and t <= i + 1
                        ),
                        row["goals"][i],
                    )

    def test_wire_cuts(self):
        D = saved("spans")
        self.assertEqual(len(D["columns"]), 91)
        retained = Counter()
        for d, a, u, k, z, P, J in D["rows"]:
            self.assertEqual(sum(r[0] for r in P), d)
            self.assertGreaterEqual(sum(r[4] for r in P), 7)
            if J is None:
                retained[d] += 1
                self.assertGreaterEqual(u, 12 - d)
                if d == 8 and u == 4:
                    self.assertEqual(sorted(r[1] for r in P), [2, 2, 2, 2, 3, 5])
            else:
                self.assertEqual(sum(P[i][1] for i in J) + z, 10)
                self.assertEqual(sum(P[i][2] for i in J), 4)
                self.assertTrue(any(r[0] > 1 for i, r in enumerate(P) if i not in J))
        self.assertEqual(retained, {7: 4, 8: 13, 9: 35})
        self.assertEqual(D["matching"], {"0": 26320, "3": 3080})
        self.assertEqual(sum(D["valencies"].values()), 3080 * 12)
        self.assertEqual(sum(k[3] for k in saved("seven")), 820)
        self.assertEqual(saved("singletons")["products"]["candidates"], 157464)
        g = saved("grid")
        self.assertEqual(sum(i[1] for i in g["orbits"]), 2592)
        self.assertTrue(all(i[2] for i in g["orbits"]))
        m = saved("moments")
        self.assertEqual(
            Counter((a, z[1]) for a, b, n, W in m["unseen"] for z in W),
            {("123", "empty"): 32, ("24", "empty"): 64, ("24", "zeroTarget"): 16},
        )
        self.assertEqual(sum(t[-1] for t in saved("quadcenters")), 4368)

    def test_wire_pairs(self):
        from itertools import permutations

        import sympy as sp

        from composition.fiftythree.moments import signs, types

        # Derive the possible marked signs from actual six-address choices.
        actions = [
            p
            for p in permutations(range(6))
            if all(p[i] // 2 == p[i + 1] // 2 for i in (0, 2, 4))
        ]

        def canonical(R):
            return min(
                tuple(sorted(sum((m >> p[i] & 1) << i for i in range(6)) for m in R))
                for p in actions
            )

        patterns = set()
        for rest in combinations(range(1, 16), 5):
            H = (0,) + rest
            rel = tuple(
                m
                for m in range(1, 64)
                if m.bit_count() % 2 == 0
                and reduce(xor, (v for j, v in enumerate(H) if m >> j & 1), 0) == 0
            )
            patterns.add(rel)
        # Permuting the six addresses covers each mark on each affine type.
        expanded = set()
        for R in patterns:
            if len(R) != 1:
                continue
            for p in permutations(range(6)):
                expanded.add((sum((R[0] >> p[i] & 1) << i for i in range(6)),))
        expanded.update(patterns)
        self.assertEqual(sorted({canonical(R) for R in expanded}), types("222"))
        d = saved("pairsets")
        self.assertEqual(sum(v[2] for v in d["negative"]), 47926)
        k = d["positive"]
        A = (0, 1, 2, 4, 3, 6)
        S = [tuple((-1) ** ((j & x).bit_count()) for x in A) for j in range(16)]
        self.assertEqual(Counter(S), Counter(signs(tuple(k["relations"]))))
        R = k["readings"]
        for v, y in zip(signs(tuple(k["relations"])), R):
            self.assertEqual(
                y, [sum(v[j] * k["weights"][j] for j in (i, i + 1)) for i in (0, 2, 4)]
            )
            self.assertGreater(len(set(y)), 1)
        self.assertEqual(
            sorted(x for i, j, *_ in k["group"] for x in (i, j)), list(range(16))
        )
        for i, j, a, b in k["group"]:
            self.assertEqual([Q(a) * x + Q(b) * y for x, y in zip(R[i], R[j])], [1] * 3)
        f = sp.Symbol("f")
        roots = Counter()
        for r, _, n, stats, checks in d["negative"]:
            self.assertEqual(n, sum(stats.values()))
            if len(r) == 1:
                self.assertFalse(any(z == "open" for u, z in checks))
            for u, z in checks:
                if isinstance(z, list):
                    self.assertEqual(z[0], "noRoot")
                    H = sp.Poly(z[1], f, domain=sp.QQ).clear_denoms(convert=True)[1]
                    roots[H.degree()] += 1
                    for a, b in product(
                        sp.divisors(abs(H.TC())), sp.divisors(abs(H.LC()))
                    ):
                        self.assertTrue(H(sp.Rational(a, b)) and H(-sp.Rational(a, b)))
        self.assertEqual(roots, {3: 18, 4: 19})
        self.assertEqual(saved("paircenters")["four"], {"1": 16})
        G = saved("onefive")
        self.assertEqual(sum(k[1] for k in G), 90090)
        self.assertEqual(sum(len(k[-1]) for k in G), 203)
        self.assertEqual(
            sorted(t[-1] for k in G for t in k[-1] if t[-1]),
            ["e**2 + 3", "e**2 - 4*e - 1"],
        )

    def test_six_marks(self):
        # Independent check on all three-triple survivors including the
        # required bad-column mask obstruction.
        records = saved("sixmarks")
        self.assertEqual(
            [(len(P), len(R)) for _, P, R in records], [(0, 0), (9, 0), (14, 16)]
        )
        for U, _, R in records:
            for V, W, a in R:
                bad = []
                for b in (U, V, W):
                    support = {x ^ a for x in b}
                    self.assertEqual(reduce(xor, support, 0), 0)
                    feasible = []
                    for v, w in combinations(support, 2):
                        H = {
                            j
                            for j in range(16)
                            if (j & v).bit_count() % 2 and (j & w).bit_count() % 2
                        }
                        if not H & {0, 1, 2, 4, 8, 15}:
                            feasible.append(H)
                    self.assertEqual(len(feasible), 1)
                    bad.append(feasible[0])
                counts = Counter(sum(j in H for H in bad) for j in range(16))
                self.assertGreater(counts[1], counts[2])

    def test_overlap_costs(self):
        d = saved("overlaps")
        self.assertEqual(len(d["cases"]), 96)
        self.assertEqual(len(d["cube"][1]), 38)
        self.assertEqual(sum(r[-1] for r in d["cube"][0]), 247)
        totals = Counter()
        for h, i, w, c, E, costs in d["cases"]:
            if not costs:
                self.assertIn((i, w), [(1, 6), (3, 5)])
                continue
            full = next(r for r in costs if r[0] == 7)
            _, (local, adaptive, fixed), *_ = full
            totals[c, max(local) + 1, adaptive, fixed] += 1
            q = [
                (a & ~(1 << i)) | ((w >> j & 1) << i) for j, a in enumerate((3, 12, 21))
            ]

            def ok(n, q=q, E=E):
                return any(
                    all(
                        sum(t for t, x in zip(T, q) if (x & m).bit_count() == 1) >= 3
                        for m in E
                    )
                    for T in product(range(n + 1), repeat=3)
                    if sum(T) == n
                )

            self.assertTrue(ok(fixed))
            self.assertFalse(ok(fixed - 1))
            for m, _, a, b in costs:
                for num, (peak, total, p, s, tree) in enumerate((a, b)):
                    self.assertLessEqual(sum(Q(1, 2**k) for k in p), 1)
                    self.assertLessEqual(sum(Q(1, 2**k) for k in s), 1)
                    self.assertEqual(len(p), m.bit_count() + num)
                    self.assertLessEqual(
                        total, peak * (h.bit_count() + 1) * (1 + 2 * adaptive)
                    )
        self.assertEqual(
            totals,
            {
                (True, 5, 5, 9): 28,
                (True, 5, 5, 6): 16,
                (False, 5, 5, 6): 32,
                (False, 3, 5, 5): 8,
                (False, 3, 5, 6): 4,
            },
        )

    def test_tariff_stock(self):
        from composition.fiftythree.countcodes import reply

        for a, b in combinations(range(32), 2):
            outcomes = {((a & u).bit_count(), (b & u).bit_count()) for u in range(32)}
            self.assertEqual(reply(a, b, True), (len(outcomes) - 1).bit_length())
        D = saved("countcodes")
        for X, j, _, _, _, limit, (cost, code, per) in D["prices"]:
            self.assertLessEqual(sum(Q(1, 1 << n) for n in code), 1)
            self.assertEqual(
                cost, sum(u + len(D["pairs"]) * e for e, (u, s) in zip(code, per))
            )
            for k, (u, s) in enumerate(per):
                self.assertEqual(sum(t[-1] for t in s), 153)
                self.assertEqual(sum((n + b) * count for i, v, n, b, count in s), u)
                self.assertLessEqual(sum(Q(1, 1 << t[2]) for t in s), 1)
                for i, v, n, b, count in s:
                    self.assertEqual(reply(i, v, j), b)
                    self.assertFalse((i | v) & (~X | (3 << (2 * k))))
                    self.assertLessEqual(n + b + code[k], limit)
        self.assertEqual(min((r[-1][0], r[0]) for r in D["prices"]), (4543, 766))
        self.assertEqual(min((r[3][1], r[0]) for r in D["prices"]), (10999, 762))

    def test_interval_counts(self):
        from math import factorial

        from composition.fiftythree.intervals import deficits, labels

        for k, H in saved("intervals")["orders"]:
            self.assertEqual(sum(H.values()), factorial(k))
            self.assertEqual(max(map(int, H)), comb(k, 2) - max(k - 3, 0))
        for k in range(3, 60):
            self.assertEqual(len(labels(range(k), 0)), 2 * k - 3)
            self.assertEqual(len(labels(range(k), 1)), comb(k, 2))
            self.assertEqual(
                len(labels([0, k - 2, *range(1, k - 2), k - 1], 0)), comb(k, 2) - k + 3
            )
        for mask in range(1, 128):
            s = mask.bit_count()
            if s >= 2:
                self.assertEqual(
                    deficits([(1, s - 1 if mask >> i & 1 else 7) for i in range(7)]),
                    [mask],
                )

    def test_wheels(self):
        d = saved("quotients")
        self.assertEqual(sum(a[-2] for a in d["census"]), 3**14)
        self.assertEqual(
            [(n, e, v) for k, n, e, t, v, i in d["census"] if k == 4 and t],
            [(5, 0, 6), (6, 0, 9), (6, 1, 144), (7, 1, 120), (7, 2, 936), (9, 0, 48)],
        )
        self.assertEqual(
            Counter(h for i, h in d["top"]), {0: 12, 1: 12, 2: 6, 3: 6, 4: 6, 5: 6}
        )
        for i, h in d["top"]:
            E = [(a, b) for b in range(2, 6) for a in range(b)]
            H = [e for j, e in enumerate(E) if i // (3**j) % 3 == 2]
            self.assertEqual(len(H), 9)
            # Every one-edge deletion has its own three-colour witness.
            masks = {
                sum((p[x] == p[y]) << j for j, (x, y) in enumerate(H))
                for u in product(range(3), repeat=4)
                if (p := (0, 1, *u))
            }
            self.assertNotIn(0, masks)
            self.assertTrue(all(1 << j in masks for j in range(9)))

    def test_relay_reservations(self):
        d = saved("relays")
        self.assertEqual(d["first"][:2], ["AABABBAB", 4])
        self.assertEqual(d["stagger"][2][0][0], [5, 2])
        for h, m, *regs in d["horizons"]:
            self.assertEqual(m, sum(len(set(d["word"][j::h])) == 2 for j in range(h)))
            if h <= 13:
                self.assertEqual(
                    min(Z[0][0] for Z in regs[0] if sum(Z[2][:3]) == h - 1),
                    2 * (h - 1) + max(0, m - 1),
                )
            for u, reg in enumerate(regs):
                self.assertEqual(bool(reg), h <= 13)
                for C, _, (a, b, f, s), paths in reg:
                    r = a + b + f
                    self.assertEqual(C, [2 * r + f, r + (s == 2)])
                    self.assertLessEqual(r - (s != -1), 11 + u)
                    for k, L in paths:
                        x, y, z = a - (k == 0), b - (k == 1), f - (k == 2)
                        self.assertEqual(len(L), len(d["word"]))
                        for i, q in enumerate(L):
                            self.assertTrue(-1 <= q < x + y + z)
                            self.assertNotIn(q, L[max(0, i - h + 1) : i])
                            if 0 <= q < x + y:
                                self.assertEqual(q >= x, d["word"][i] == "B")

    def test_transport_promises(self):
        d = saved("deadlines")
        self.assertEqual(d["obligations"], [[4], [5], [4], [2, 5]])
        self.assertEqual(d["common"], [[2, 4, 5]])
        for obs, G, stats in d["branches"]:
            for (a, b, n), front, hist in stats:
                self.assertEqual(sum(v for _, v, p in hist), comb(15, a))
                if (a, b) == (2, 2):
                    self.assertEqual(sorted(v for _, v, p in hist), [27, 78])
                for (u, v, z, bits), (P, T) in front:
                    self.assertEqual(len(P), a)
                    for cell, (Q2, M) in zip(G, T):
                        self.assertEqual(len(Q2), b)
                        self.assertLessEqual(len(M), 1 << bits)
                        e = len(set(P) - set(Q2))
                        self.assertLessEqual(e, u)
                        for i in cell:
                            self.assertTrue(
                                any(
                                    len(R) == n
                                    and set(d["obligations"][i]) <= set(R)
                                    and len(set(Q2) - set(R)) <= min(z - e, v)
                                    for R in M
                                )
                            )

    def test_mark_tariff(self):
        from composition.fiftythree.marksprice import costs, optimize

        d = saved("marksprice")
        self.assertEqual([len(x["rows"]) for x in d], [3, 1, 24])
        self.assertEqual([len(x["switches"]) for x in d], [0, 0, 115])
        T = d[-1]
        for a, b, k, q, j in product((0, 2, 4, 17), repeat=5):
            self.assertEqual(
                optimize(T["coeffs"], a, b, k, q, bool(j))[0], min(409 + a, 406 + 2 * a)
            )
        for (i, u, t), a, b, p, q, *modes in T["switches"]:
            S = [x[:] for x in T["initial"]]
            S[i][u] = t
            F = [costs(S, r) for r in T["rows"]]
            for j, K in enumerate(modes):
                prev = -1
                for l, (v, tied, after) in enumerate(K):
                    x = Q(v)
                    self.assertGreater(x, prev)
                    prev = x
                    y = (x + Q(K[l + 1][0])) / 2 if l + 1 < len(K) else x + 100
                    for w, Z in ((x, tied), (y, after)):
                        self.assertEqual(list(optimize(F, w * a, w * b, p, q, j)[1]), Z)

    def test_symbolic_inspection(self):
        from functools import cache
        from random import Random

        from composition.fiftythree.inspection import price, terms

        D = saved("inspection")
        self.assertEqual(
            [sum(n for (g, p, v), n in F if v) for F in D["rates"]],
            [16372, 1415, 24, 0],
        )

        def direct(A, B, r, rent, f, marks):
            @cache
            def walk(data, k):
                answer = min(
                    max(A[i] + B[i] for i, t in data), r + max(A[i] for i, t in data)
                )
                if all(t for i, t in data):
                    answer = min(answer, max(B[i] for i, t in data) + r + rent)
                if k == 3:
                    return answer
                for m in marks:
                    H = [
                        tuple(
                            (i, t + int((A[i] == m) != v))
                            for i, t in data
                            if not t or (A[i] == m) == v
                        )
                        for v in [True, False]
                    ]
                    if all(H):
                        answer = min(
                            answer, (f if k else 0) + max(walk(q, k + 1) for q in H)
                        )
                return answer

            return walk(tuple((i, 0) for i in range(len(A))), 0)

        A, B = (3, 8, 10), (10, 4, 1)
        self.assertEqual(
            [direct(A, B, 3, 3, 1, M) for M in [A, [3], [8], [10]]], [12, 13, 13, 13]
        )
        rng = Random(153)
        for n in (1, 2, 3, 4, 6, 7, 9):
            for _ in range(18):
                A, B = ([rng.randrange(15) for i in range(n)] for _ in range(2))
                r, rent, f = rng.randrange(9), rng.randrange(4), rng.randrange(4)
                self.assertEqual(
                    price(terms(A, B, r, rent), f), direct(A, B, r, rent, f, set(A))
                )

    def test_short_suffix(self):
        from composition.fortyeight.fold import BITS, ORDERS, intersections, replay

        cells = past(24, "dispatch")["cells"]
        sols = iter(saved("holes"))

        def test(a, b, c, H, S, bad):
            item = next(sols)
            self.assertEqual(item["case"], [a, b, list(c)])
            x = item["core"][1][0]
            self.assertEqual(
                sum(r[3] for r in item["outcomes"]),
                247 * sum(v for e, v in item["cuts"]),
            )
            self.assertEqual({e[1] for e, v in item["cuts"]}, {1, 4, 6, 8})

            def earliest(s, t):
                V = [set() for _ in H]
                full = set()
                for order in ORDERS:
                    U = {(s, 0), (t, x)}
                    for e in order:
                        for k, y in U:
                            V[k].add(y)
                        U = {(H[k][BITS.index(e)], y | e) for k, y in U}
                    full.update(U)
                for dep in range(6):
                    for k, y in full:
                        V[k].add(y)
                    if any(g and not all(intersections(g, cells)) for g in V):
                        return dep
                    full = {
                        (H[k][j], y | z) for k, y in full for j, z in enumerate(BITS)
                    }

            for i, j in item["control"]:
                self.assertEqual(earliest(i, j), 5)
            for dep, q, g, n, i, j, k, v, z, h in item["outcomes"]:
                b = H[k][v]
                self.assertNotEqual(b, z)
                H[k][v] = z
                self.assertEqual(earliest(i, j), dep)
                H[k][v] = b

        replay({}, None, test)
        self.assertIsNone(next(sols, None))

    def test_length_signals(self):
        import math

        from composition.fiftythree.shorter import one

        d = saved("shorter")
        full = [q[2] for panel in past(41, "packing") for q in panel if q[0] >= 1000]
        self.assertEqual(len(d), 20)
        self.assertEqual(sum(bool(r["prefix"][3]) for r in d), 8)
        for r in d:
            n, t = r["n"], r["tick"]
            total, cost, install, fee, plan = r["prefix"]
            self.assertGreater(r["common"][0], r["one"][0])
            self.assertGreaterEqual(r["one"][0], r["by"][0])
            self.assertGreaterEqual(r["by"][0], r["oracle"])
            self.assertEqual(total, cost + install + fee)

            def memory(U, J, n=n):
                if type(U[-1]) is int:
                    self.assertEqual(sorted(U), list(range(n)))
                    return (math.factorial(n) - 1).bit_length() + 1
                S = U[0]
                self.assertTrue(S and not S & ~J and not S & (J & -J))
                return J.bit_count() + memory(U[1], S) + memory(U[2], J ^ S)

            self.assertEqual(install, memory(plan, (1 << n) - 1))
            output = bits = 0
            for i in range(0, len(full), n):
                for pivot in range(n):
                    P = plan
                    while type(P[-1]) is not int:
                        bits += 1
                        P = P[1 if P[0] >> pivot & 1 else 2]
                    h = n * t
                    for j in P:
                        row = full[(i + j) % len(full)]
                        h, b = one(row[:1] if pivot == j else row, h, t)
                        output += b
            self.assertEqual((bits, output), (fee, cost))

    def test_signature_shift(self):
        from composition.fiftythree.support import unsigned

        for price, fee, keys, task, T, (fit, held, det) in saved("support"):
            self.assertEqual(Q(fee), Q(2, 5))
            self.assertEqual(fit[4], "-2")
            self.assertGreater(Q(held[4]), 0)
            m, total, paid, novel, alien = T[-1]
            self.assertEqual(held[0], total)
            self.assertEqual(len(list(unsigned(m))), total)
            self.assertEqual([v for n, v, i, j in det], [alien, paid, novel])
            for n, k, i, j in det:
                if k:
                    self.assertEqual(i, n - k + 1)
                    self.assertLessEqual(20 * comb(n - k, j), comb(n, j))
                    self.assertGreater(20 * comb(n - k, j - 1), comb(n, j - 1))

    def test_downstream_bit(self):
        D = saved("addressesrd")
        active = D["active"]
        self.assertEqual(len(active), 27)
        self.assertFalse({r[0] for r in active} & {t["source"] for t in saved("rdic")})
        other = []
        for i, *_, z in old("rdic")["training"] + old("rdic")["held"]:
            L = z["rows"]
            self.assertEqual(len(L), 77)
            K = [(sum(x[:4]), max(x[:4]), -x[4], x[5]) for u, t, x, w, b in L]
            tied = [[k, p[2][6]] for k, p in enumerate(L) if K[k] == min(K)]
            other.append({"rows": tied, "charges": [r[-1] for r in L], "source": i})
        T = other + D["tests"] + saved("rdic")
        failed = []
        for r in T:
            z = r["charges"]
            G = r["rows"]
            level = lambda h, G=G: next((k for k, t in G if t >= h), G[0][0])
            self.assertEqual(min(z), min(z[:64]))
            self.assertTrue(all(i < 64 for i, b in G))
            self.assertEqual(z[level(max(b for i, b in G))], min(z))
            if "rule" in r:
                self.assertEqual(level(5), r["rule"])
                self.assertEqual(r["addresses"], 2)
            if z[level(5)] != min(z):
                failed.append(r["source"])
        self.assertEqual(failed, [11754])

    def test_temporal_forecast(self):
        from composition.fiftytwo.founders import score

        d = saved("founders")
        self.assertEqual(d["seeds"], 280)
        v = 0
        for name, n, k, S, U in d["cohorts"]:
            self.assertEqual((n, k, len(U)), (120, 120, 40))
            for rec, truth in zip(
                S, score(U, past(47, "founders")["prices"]), strict=True
            ):
                reward, h, j, T, _A = truth
                self.assertEqual(rec[:8], [reward, h, j, *T[:5]])
                self.assertEqual(rec[8:], [max(0, T[0]), 0, []])
                self.assertEqual(T[1], T[2])
                v += T[1]
        self.assertEqual(v, 297)

    def test_owner_prices(self):
        from composition.fiftythree.owners import sources

        P, regimes = sources()
        for G, item in zip(regimes, saved("owners"), strict=True):

            def groups(A, G=G):
                rows = [[] for _ in A]
                for i, t in enumerate(G):
                    J = [j for j, u in enumerate(A) if u in t]
                    if J:
                        rows[min(J)].append(i)
                return rows

            B = groups(P)
            self.assertEqual(Counter(map(len, B)), {1: 2, 2: 67, 3: 14})
            paid = {x for R in B for x in R[:-1]}
            free = {R[-1] for R in B}
            self.assertEqual(len(paid), 95)
            for (tag, objective), (i, j, u, v, w, remove, drop, best, dist) in item[
                "front"
            ]:
                A = P[:]
                A[i], A[j] = u, v
                self.assertEqual(len(set(A)), 83)
                self.assertEqual(len(set(A) & set(P)), 81 + tag)
                H = groups(A)
                self.assertTrue(all(j + len(R) <= 83 for j, R in enumerate(H)))
                R = {x for g in H for x in g[:-1]}
                U = {g[-1] for g in H if g}
                self.assertTrue(paid | free <= R | U)
                self.assertEqual(
                    [w, remove, drop], [len(R), len(paid & U), len(R & free)]
                )
                price = [
                    min(g[::-1].index(x) for x in g if x in paid)
                    for g in H
                    if set(g) & paid
                ]
                self.assertEqual([best, dist], [len(price), sum(price)])
            for j, hist in enumerate(item["hist"]):
                self.assertEqual(min(k[0] for k, n in hist), 95)
                self.assertEqual(max(k[1] for k, n in hist), 3 if j != 2 else 2)
                self.assertEqual(min((-k[3], k[4]) for k, n in hist), (-81, 81))
                self.assertTrue(all(k[1] <= k[2] for k, n in hist))

    def test_repair_certificates(self):
        from composition.fiftythree._topology import BANK, FOREST, edited
        from composition.fiftythree.topology import direct

        D = saved("topology")
        self.assertEqual(D["prices"], [927, 185, 185])
        self.assertEqual(D["commonTriple"], 11403)
        self.assertEqual(len(D["common"]), 14)
        k = D["fit"]["repair"]
        for E, j in D["collisions"]:
            T = edited(E)
            self.assertEqual(direct(T, BANK), direct(FOREST[j], BANK))
            for G in (D["common"], k):
                self.assertEqual(
                    (direct(T, G) ^ direct(FOREST[j], G)).bit_count(),
                    len(G) if G is not k else 3,
                )
        self.assertEqual(
            sum(
                sum(n for (before, after), n, _ in r if after < 3)
                for _, r, g in D["held"]
            ),
            82,
        )
        # Rebuild the smaller certificate directly as a list of clade
        # inequalities. Verify every possible triple through its LCA.
        J = saved("jointtrees")
        self.assertEqual(J["prices"], [37, 6, 6])
        from composition.fiftythree.jointtrees import certify

        rows = [([0, *E[:1], E[1:], j, v], p) for (E, j, v), p in D["fit"]["dual"]]
        self.assertEqual(certify(rows), D["prices"])
        self.assertEqual(
            [sum(n for v, n in H) for tag, b, H in J["edits"]], [22220, 930, 88350]
        )
        self.assertTrue(all(min(v[1:]) >= 3 for tag, b, H in J["edits"] for v, n in H))

    def test_restart_counts(self):
        D = saved("display")
        self.assertEqual([n for first, n in D["prior"]], [138, 174, 111, 171])
        for h, U in D["orders"]:
            self.assertEqual(len(U) * h, 288)
            self.assertEqual([q for t, F, R in U for q in R], [319, 341, 363] * 96)
            self.assertTrue(
                all(
                    len(F) == h and t > 0 and all(min(x, y) > 0 for x, y in F)
                    for t, F, R in U
                )
            )

    def test_hot_lag(self):
        from composition.fiftythree.reentry import account, bulk, cap

        n = 4
        b = bulk(n)
        self.assertEqual((b, cap(n, 2)), (7, 5))
        for seq in product(((0, 0), (1, 3), (2, 3), (2, 5), (8, 7)), repeat=4):
            x = 0
            hot = 0
            plan = []
            for w, u in seq:
                q = n - w - (u if hot else cap(n, w))
                x = max(0, min(b, x + q))
                buy = int(x == b or (hot and x > 0))
                plan.append((n, w, u, q, hot, buy, x, ()))
                hot = buy
            ans = account(plan)

            def cost(z, seq=seq):
                return sum(w + u if y else n for y, (w, u) in zip(z, seq)) + b * sum(
                    y > t for t, y in zip((0, *z), z)
                )

            self.assertEqual(ans[6], min(cost(z) for z in product(range(2), repeat=4)))
        for freq, meter, plans, trace in saved("reentry"):
            self.assertEqual(len(plans), 144)
            self.assertEqual(meter["verified"], 144 * 121)
            self.assertEqual(
                sum(r[7] for r in plans),
                sum(
                    meter[k] for k in ("trackedWrites", "updates", "scans", "rebuilds")
                ),
            )
            self.assertTrue(all(0 <= r[5] - r[6] - r[8] <= r[11] for r in plans))

    def test_date_advice(self):
        from composition.fiftythree.permits import charge

        d = saved("dates")
        self.assertEqual(min(sorted(t)[1] for t in d["regret"]), 18704)
        self.assertEqual(len(d["regret"]), 13)
        for i, t in enumerate(d["regret"]):
            self.assertEqual(t.index(0), i)
            # Directly add each horizon, separating trigger and training.
            bills = []
            for j in range(13):
                s = 0
                for h in range(17, 24):
                    s += int(h >= 6 + j)
                    for k, (uv, a, b) in enumerate(d["packets"][: h + 1]):
                        x, y = b if i < 12 and k >= i + 6 else a
                        use = j == 12 or k < 6 + j
                        s += 2 * (
                            (y if use else x)
                            + int(6 <= k < min(18, 6 + j))
                            + (sum(uv) if k <= min(6 + j, 17) else 0)
                        )
                bills.append(s)
            self.assertEqual([x - min(bills) for x in bills], t)
        p = saved("permits")
        self.assertEqual([r[1][4][3] for r in p], [0, 1, 0, 0, 0])
        b = saved("batches")
        for _, rules, _, pair in p:
            rows, held = pair or [b["rows"], b["held"]]
            for a, h, q in zip(rows, held, rules[4][-1], strict=True):
                self.assertEqual([charge(a, j)[0] for j in range(6, 19)], h[-1])
                self.assertTrue(q[5] == 18 or q[4] <= 3)

    def test_exchange_cache(self):
        from composition.fiftythree.exchange import bill

        G = saved("exchange")
        self.assertEqual(len(G), 28)
        for _, steps, groups in G:
            self.assertGreaterEqual(steps, 20)
            for s, (r, prices) in zip([3750, 15000], groups, strict=True):
                self.assertEqual(s, r[0])
                self.assertEqual(prices, bill(r))
                for (
                    h,
                    cap,
                    total,
                    saved_count,
                    k,
                    g,
                    buy,
                    little,
                    direct,
                    built,
                    full,
                    small,
                ) in prices:
                    self.assertEqual(total, 8 * h * s)
                    self.assertLess(saved_count, total)
                    self.assertGreaterEqual(small, direct if not little else built)
                    self.assertGreaterEqual(full, built if buy else direct)

    def test_budget_exceptions(self):
        from composition.fiftythree.waivers import profile

        E = saved("waivers")
        self.assertEqual(sum(r[0] for r in E["counts"].values()), 1980)
        self.assertEqual([profile(7, 5, 3, e)[0] for e in [None, 3]], [7, 6])
        for (n, k, t, e), h, r, d, fees, clients, W in E["examples"]:
            self.assertEqual(len(clients), h)

            def violates(P, clients=clients, fees=fees):
                return {
                    i
                    for i, (site, f, b) in enumerate(clients)
                    if (site is not None and site not in P)
                    or sum(fees[f][j] for j in P) > b
                }

            self.assertTrue(all(violates(P) for P in combinations(range(n), k)))
            self.assertEqual([violates(P) for P in W], [{i} for i in range(h)])

    def test_waiter_changes(self):
        from composition.fiftythree.waiters import paths, regions, tariffs

        for req, S, L in saved("waiters"):
            for (cap, fixed), (size, keep) in zip(
                [(1, True), (1, False), (3, False)], L, strict=True
            ):
                P = paths(req, S, cap, fixed)
                self.assertEqual(len(P), size)
                for j, (p, f, w, h) in enumerate(
                    product([0, 1, 3], [0, 1, Q(7, 4), 2], [Q(1, 4), 1], [0, 1])
                ):
                    val = min(max(tariffs(t, p, f, w, h)) for t in P)
                    self.assertEqual(
                        val < 5 + p + f, regions(req, tuple(S), p, f, w, h, cap == 3)
                    )
                    self.assertEqual(
                        val < 5 + p + f,
                        any(max(tariffs(t, p, f, w, h)) < 5 + p + f for t, v in keep),
                    )

    def test_lists_after_erasure(self):
        D = saved("backup")
        self.assertEqual(D["graphs"], 6258)
        self.assertEqual([p for p, t in D["index"]], old("harmonics")["uniform"])
        self.assertEqual(
            [t[:2] for t in D["prices"]],
            [[[13, 14, 13, 14], 55], [[14, 14, 14, 14], 50]],
        )
        ((n, _p, m, _both, menus, plans),) = D["patterns"]
        self.assertEqual((n, m), (105, 3))
        for j, L in enumerate(plans):
            a = 7 if j % 2 == 0 else 40
            H = sorted({x for t, c, d in L for x in t if x != a})
            self.assertEqual((len(H), H[1] - H[0]), (2, 8))
            self.assertEqual(len(L), 3)
            self.assertIn(H[0], menus[j % 2])

    def test_answer_prices(self):
        from composition.fiftythree.tariffs import bound, pay

        self.assertEqual([t[2] for t in saved("paid")], ["unsat"] * 3)
        D = saved("tariffs")
        for t in D["frontiers"]:
            n = t["n"]
            self.assertEqual(sum(z[1] for z in t["prices"]), 1764)
            self.assertEqual(pay(t["graphs"][1], 2, 5, 1, 12), [5, 9, 12][n - 1])
        for n in range(1, 13):
            r = bound(n, 0, True)
            checks = list(range(1, r + 1))
            self.assertTrue(len(set(checks)) == r and max(checks) < 1 << (r - n))
            if n <= 6:
                seen = set()
                for w in range(1 << r):
                    z = reduce(xor, [v for j, v in enumerate(checks) if w >> j & 1], 0)
                    if z:
                        continue
                    ball = {w} | {w ^ (1 << j) for j in range(r)}
                    self.assertFalse(seen & ball)
                    seen |= ball
                self.assertEqual(len(seen), (r + 1) * (1 << n))

    def test_receipt_class_costs(self):
        from composition.fiftythree.receipts import FAMILY, frequencies, verify

        D = saved("receipts")
        for law, (mass, F) in D.items():
            for kind, points in F.items():
                b, group = FAMILY[kind]
                for w, total, seq, charts in points:
                    rows = frequencies(seq)
                    self.assertEqual(sum(t[law] for v, m, t in rows), mass)
                    self.assertEqual(
                        verify(rows, dict(charts), b, law, group), (total, w)
                    )
        rows = frequencies("01122303324")
        self.assertTrue(
            all(m >> (5 if 3 <= v.bit_count() <= 6 else 0) & 1 for v, m, t in rows if m)
        )

    def test_degree_and_chaining(self):
        from composition.fiftythree.receipts import frequencies
        from composition.fiftythree.selector import supports

        self.assertEqual(saved("selector")["degree"][0][:2], [2, 12])
        self.assertEqual(
            Counter(len(e[4][1]) if e[4] else 3 for e in saved("products")),
            {1: 6, 2: 4, 3: 2},
        )
        for seq, i, j, hist, ordinary, (tries, chain) in saved("chains"):
            self.assertEqual(hist, [[3, 20], [4, 12]])
            E, M, (u, v), L = chain
            for b, G in enumerate(supports(frequencies(seq), i, j)):
                for x in G:

                    def bit(k, x=x):
                        return (x & k).bit_count() % 2

                    def affine(q, bit=bit):
                        return bit(q[0]) ^ q[1]

                    self.assertEqual(
                        affine(E) ^ (affine(M) & (bit(u) * bit(v) ^ affine(L))), b
                    )

    def test_grouped_game(self):
        from composition.fiftythree._lottery import solve

        def exact(pair):
            return Q(*map(int, pair))

        L = saved("lottery")
        M = {tuple(g): list(map(exact, z)) for g, z in L["active"]}
        for k, r, I, J, x, y, q, t, V in L["certificates"]:
            G = [M[tuple(j)] for j in J]
            A = [[g[i] for i in I] for g in G]
            a, b = list(map(exact, x)), list(map(exact, y))
            self.assertEqual(solve(A), (a, exact(q)))
            self.assertEqual(solve(list(zip(*A))), (b, exact(q)))
            self.assertGreater(min(a + b), 0)
            if k == 15:
                self.assertEqual(len(I), 10)
                self.assertTrue(
                    all(
                        sum(w * g[j] for w, g in zip(b, G)) > exact(q)
                        for j in set(range(15)) - set(I)
                    )
                )
        self.assertEqual(L["strict"][:2], [5, 28])
        self.assertEqual(L["rotations"][-1][:2], [20480, 28])

    def test_fox_levels(self):
        from composition.fiftythree._fox import bank, dot
        from composition.fiftythree.foxfaces import formula

        G = saved("fox")
        self.assertEqual(sum(r[1] for r in G["levels"]), comb(36, 7))
        self.assertEqual(len(G["bans"]), 667)
        rows, extra, banks = bank()
        for price, n, N, tests in G["levels"]:
            self.assertEqual(sum(t[-1] for t in tests), n)
            for mask, k, point, j, b, M, r in tests:
                u = tuple(map(int, point))
                vals = [abs(int(dot(x, u))) for x in rows + extra]
                top = max(vals)
                hits = [
                    z * Q(price).denominator > Q(price).numerator * top for z in vals
                ]
                self.assertEqual(sum(hits[: len(rows)]), b)
                self.assertEqual(
                    sum(1 << j for j, x in enumerate(hits[len(rows) :]) if x), M
                )
                self.assertEqual(k, 7 - b - (M & banks[j]).bit_count())
                self.assertEqual(mask, M & ~banks[j])
        for ban, i, n, F, union, w in G["bans"]:
            v, core, h, num = formula(set(ban))
            self.assertEqual((v, num, sorted(core)), (i, n, F))
            self.assertTrue(core <= set(w) and (not h or h & set(w)))
            self.assertFalse(set(w) & set(ban))

    def test_fox_forced_losses(self):
        from composition.fiftythree._fox import bank, dot

        K, A, B = bank()
        G = saved("foxfaces")
        f = saved("fox")
        for entry in G["active"]:
            j = entry["level"]
            u = tuple(map(int, entry["point"]))
            price = Q(f["levels"][j][0])
            self.assertEqual(entry["atLeast"], f["levels"][j][2])
            self.assertIsNone(entry["control"][3])
            values = [abs(int(dot(v, u))) for v in K + A]
            high = {
                i for i in range(len(A)) if values[i + len(K)] > max(values) * price
            }
            self.assertEqual(sorted(high), entry["higher"])
            self.assertEqual(
                entry["activeBanks"],
                [i for i, m in enumerate(B) if all(not m >> k & 1 for k in high)],
            )
            self.assertEqual(sum(x > max(values) * price for x in values[: len(K)]), 4)
            self.assertEqual(
                sorted(
                    {len(set(c) & high) for ban, i, n, c, *_ in f["bans"] if i == j}
                ),
                [2],
            )

    def test_clock_brackets(self):
        from composition.fiftythree.rational import U, evaluate

        y = saved("rational")
        E = list(map(int, old("clocks")["E"]))
        self.assertEqual(y["first"], 532469)
        a, b = map(Q, y["slope"])
        self.assertLess(evaluate(E, U(a)), 0)
        self.assertGreater(evaluate(E, U(b)), 0)
        h, k = map(Q, y["radius"])
        for n, i, j, steps, *checks in y["brackets"]:
            u, v = Q(i), Q(j)
            self.assertEqual(v - u, Q(1, u.denominator * v.denominator))
            self.assertLessEqual(max(u.denominator, v.denominator), n)
            self.assertLess(n, u.denominator + v.denominator)
            self.assertLess(u, a)
            self.assertLess(b, v)
            if checks:
                l, r = map(Q, checks[:2])
                self.assertGreater(h - r, Q(762, 1000) * (a - u))
                self.assertLess(k - l, Q(764, 1000) * (b - u))
        p = saved("perturb")
        self.assertEqual(p["cells"], 9088)
        self.assertEqual(p["late"], old("clocks")["late"])
        self.assertEqual(p["early"], old("clocks")["early"])
        intervals = [list(map(Q, v)) for v in p["intervals"]]
        for j in (0, 2):
            self.assertLess(intervals[0][j + 1], intervals[1][j])
            self.assertLess(intervals[1][j + 1], intervals[2][j])
        self.assertLessEqual(intervals[1][0], a)
        self.assertLessEqual(b, intervals[1][1])
        for name, d in [("W", 6), ("E", 3)]:
            W = list(map(int, p[name]))
            for i in range(d):
                self.assertEqual(W[i] + W[i + 2 * d], 2 * W[i + d])

    def test_phase_supports(self):
        C = saved("recession")
        self.assertEqual((C["settings"], C["faces"], C["rays"]), (816, 2448, 446))
        self.assertEqual(len(C["positive"]), 48)
        self.assertTrue(
            all(u == 1 and n == 3 and R == [[1, 1, 1]] for q, u, n, R in C["positive"])
        )
        G = saved("pairphase")
        self.assertEqual(G["pairs"], 153)
        self.assertEqual(G["extent"], 10)
        self.assertGreater(Q(G["first_reordering"]), 10)
        self.assertLess(Q(G["first_reordering"]), 11)

    def test_phase_prices(self):
        from composition.fiftythree._phase import table
        from composition.fortythree.phase import observe

        S, L, T = table()
        R = saved("initialphase")
        self.assertEqual(len(R["cases"]), 14)
        self.assertEqual(R["policies"], 60152)
        self.assertEqual(R["unit"], S)
        self.assertEqual(R["interval"], [L[2], L[11]])

        def point(v, m, e, f):
            a, b, c, d = map(Q, v)
            return a + b * m + c * e + d * f

        for u, w in product([0, 10], repeat=2):
            last = Q(0)
            for i, (stop, q, pair, bill) in enumerate(R["cases"]):
                end = point(stop, 0, u, w) if stop else Q(100000)
                self.assertGreater(end, last)
                if i in (1, 7, 10):
                    self.assertEqual(end - last, Q(474204, S) + u + w)
                for margin in ((last + end) / 2, end):
                    p = [point(v, margin, u, w) for v in pair]
                    self.assertEqual(sum(map(abs, p[:3])), point(bill, margin, u, w))
                last = end

        # Scalar dynamic program. Re-evaluate the exact physical game without
        # any use of profiles, pruning, SMT or assumptions about optimal actions.
        for idx, u, w in [(0, 0, 10), (7, 0, 0), (10, 10, 0), (13, 10, 10)]:
            stop, q, pair, bill = R["cases"][idx]
            margin = point(stop, 0, u, w) if stop else Q(10001)
            J = [v + S * (w * (v == L[11]) - u * (v == L[2])) for v in L]
            for j, ps in zip(q, pair[:3]):
                amt = S * point(ps, margin, u, w)
                self.assertEqual(amt.denominator, 1)
                J[j] += amt.numerator

            def groups(G, d, k):
                if k < 0:
                    return [G]
                return [[t for t in G if observe(t, d, k) == b] for b in (0, 1)]

            cuts = range(-1, 3)
            best = [10**90] * 2
            for k, r in product(cuts, repeat=2):
                U = groups(T, 1, k)
                for ends in product(range(3), repeat=1 + (r >= 0)):
                    Z = {
                        t: J[6 * ends[int(r >= 0 and observe(t, 3, r))] + t[3]]
                        for t in T
                    }
                    target = int(r in (0, 1) and ends[0] != ends[1])

                    def part(G, cuts=cuts, J=J, Z=Z):
                        prices = []
                        for p in cuts:
                            H = groups(G, 2, p)
                            if all(H):
                                for a in range(3):
                                    prices.append(
                                        256 * S * (p >= 0)
                                        + max(
                                            min(
                                                max(
                                                    J[6 * a + t[1]]
                                                    + J[6 * b + t[2]]
                                                    + Z[t]
                                                    for t in A
                                                )
                                                for b in range(3)
                                            )
                                            for A in H
                                        )
                                    )
                        return min(prices)

                    best[target] = min(
                        best[target],
                        S * (1 + 256 * ((k >= 0) + (r >= 0))) + max(map(part, U)),
                    )
            self.assertEqual(best[0] - best[1], margin * S)

    def test_normal_price(self):
        Z = saved("normals")
        systems = Z["systems"]
        U = {j: (a, b, m) for j, (a, b, m) in enumerate(past(51, "banks")["proof"])}
        U.update({j: (a, b, m) for j, a, b, m in Z["extra"]})
        p = past(51, "banks")["prices"]
        for k, w, m in U.values():
            mask = sum(
                1 << l
                for l, r in enumerate(systems[k])
                if sum(a * b for a, b in zip(w, r))
            )
            self.assertEqual(m, mask)
        self.assertEqual(
            sum(sum(t["counts"]) for t in Z["catalogues"]),
            sum(
                [
                    1,
                    49,
                    1083,
                    14099,
                    117750,
                    647091,
                    2215470,
                    3993893,
                    1,
                    37,
                    595,
                    5422,
                    30228,
                    104319,
                    209297,
                    189905,
                ]
            ),
        )
        candidate = [0, 1, 2, 3, 4, 5, 8, 9, 10, 15, 18, 26, 27, 31]
        self.assertEqual(sum(p[i] for i in candidate), 47110)
        self.assertEqual(
            min(sum(U[k][2] >> i & 1 for i in candidate) for k in range(119)), 4
        )
        self.assertEqual(sum(U[119][2] >> i & 1 for i in candidate), 3)
        self.assertEqual(reduce(xor, (U[j][2] for j in Z["odd"])), (1 << 66) - 1)

        def loads(V):
            return [sum(c * ((U[j][2] >> l) & 1) for j, c in V) for l in range(66)]

        weights = Z["parity"][0]
        self.assertEqual(sum(sorted(loads(weights))[-21:]), 319)
        self.assertEqual(sum(c for j, c in weights), 53)
        self.assertGreater(min(c for j, c in weights), 1)
        self.assertEqual(
            [a[2] for a in Z["prices"]],
            [26885, 30258, 36995, 47375, 60820, 74538, 84920, 95769],
        )
        S = dict(Z["chosen"])
        for r, w, price, cuts, ends in Z["dual"]:
            self.assertEqual(len(S[r]), w)
            self.assertEqual(sum(p[i] for i in S[r]), price)
            C = sorted(2 * q - v for q, v in zip(p, loads(cuts)))
            self.assertEqual(C[w - 1 : w + 1], ends)
            self.assertEqual(sum(C[:w]) + r * sum(v for j, v in cuts), 2 * price)
            self.assertGreater(min(C), 0)
            for _, _, m in U.values():
                self.assertGreaterEqual(sum(m >> l & 1 for l in S[r]), r)

    def test_unrestricted_normals(self):
        Z = saved("normals")
        R = Z["menu"]
        B = Z["banks"]
        self.assertEqual(len(B), 266)
        self.assertEqual(len(set(B)), 266)
        W = [
            sum(1 << j for j, t in enumerate(R["masks"]) if (b & t).bit_count() < 3)
            for b in B
        ]
        self.assertTrue(all(u & v for u, v in combinations(W, 2)))
        i, j, k = R["triple"]
        self.assertEqual(W[i] & W[j] & W[k], 0)
        self.assertEqual(len(R["masks"]), 1613)
        self.assertEqual(len(R["pairs"]), 38)
        self.assertEqual(R["old"], 20)
        self.assertTrue(
            all(all(w & (1 << i | 1 << j) for w in W) for i, j in R["pairs"])
        )
        self.assertEqual(
            max(sum(w >> i & 1 for w in W) for i in range(len(R["masks"]))), 264
        )

    def test_packed_records(self):
        from composition.fiftythree._packing import FORMATS, decoder, encode, schedule
        from composition.fiftythree.streams import inspect

        # Fewer bits in the pointer than in the global escape address.
        # Include the exact lower sentinel and both signed endpoints.
        Q = [
            (a, b, True)
            for a in (-326, -2, -1, 0, 1, 326)
            for b in (-1458, -2, 0, 1, 1458)
        ]
        L = Q * 3
        for F in FORMATS:
            plan = schedule(L, F, 11)
            data = encode(L, F, 11, plan)
            self.assertEqual(
                [(x, y) for x, y, _ in L], [decoder(data)(i)[:2] for i in range(len(L))]
            )
            totals, _ = inspect(L, data, list(reversed(range(len(L)))), False, {})
            self.assertEqual(
                totals[4],
                totals[0]
                + sum(
                    (p + k - 1) // 8 - p // 8
                    for i in range(len(L))
                    for p, k in decoder(data)(i)[2]
                ),
            )
        L = [(-2, -24, True), (1, 1, True), (-326, 1458, True), (-3, -1458, False)] * 10
        data = encode(L, FORMATS[5], 4, [(0, 3, 2, 2)] * 10)
        read = decoder(data)
        for i in range(len(L) - 1, -1, -1):
            self.assertEqual(L[i][:2], read(i)[:2])

    def test_stream_optimum(self):
        from composition.fiftythree._packing import FORMATS, optimal, schedule

        z = saved("streams")
        self.assertEqual(z["summary"][6][:3], [5, 735252, 882])
        self.assertEqual(sum(r[-1] for r in z["records"] if r[3] < 0), 14178)
        for i, B, K, C in z["summary"]:
            T = [r for r in z["records"] if r[3] == i]
            self.assertEqual(sum(r[2] for r in T), 363353)
            self.assertEqual(sum(r[6] for r in T), B)
            self.assertEqual(C[0], 2 * 363353 + K)
            self.assertEqual(C[2], C[1] + 7 * C[0])
            self.assertEqual(
                64 * (B - 96) + z["formats"][max(i, 0)][3] * C[2], sum(r[8] for r in T)
            )
        # Compare the C++ minimum against direct enumeration on a test stream.
        L = [(j % 7 - 3, (-1) ** j * (2 ** (j % 11) - 1), True) for j in range(31)]
        R = optimal({1: L})[1]
        for fmt, (length, price, esc, bits) in zip(FORMATS, R):

            def cost(n, fmt=fmt):
                plan = schedule(L, fmt, n)
                return sum(v for v, *_ in plan) + 8 * (
                    -sum(k for _, k, *_ in plan) * fmt[1] % 8
                )

            self.assertEqual(
                (price, length), min((cost(n), n) for n in range(1, len(L) + 1))
            )

    def test_composed_prices(self):
        from composition.fiftythree._serial import compose, graph

        G = saved("serial")
        self.assertEqual(len(G["table"]), 8)
        gaps = []
        for Z in G["table"]:
            self.assertEqual(len(Z["cases"]), 36)
            for anon, d, i, j, Q0, S, H, E, R in Z["cases"]:
                self.assertEqual(S[:2], H[:2])
                self.assertEqual(min(E), H[-1])
                self.assertLessEqual(S[-1], H[-1])
                if not d or (anon and i == 0) or (not anon and j < 2):
                    self.assertEqual(S, H)
                if (anon, i, j) in [(True, 1, 0), (False, 0, 2)] and H != S:
                    gaps.append(Q(H[-1] - S[-1], Z["unit"]))
                self.assertTrue(all(x < u and y > v for (x, y), (u, v) in pairwise(Q0)))
        self.assertEqual(gaps, [Q(1, 4), Q(2, 7)])
        for i, j in [(0, 2), (1, 1)]:
            z = G["table"][1 if i == 0 else 2]
            unit = z["unit"]
            p, u, v, d = [Q(x, unit) for x in z["fees"]]
            H = compose(graph(i, bool(i)), graph(j, bool(i)), [p, u, v], d)
            self.assertEqual(H[2][-1] - H[1][-1], Q(3) if i else Q(2, 7))

    def test_reply_fee_law(self):
        from composition.fiftythree._serial import compose, graph

        self.assertEqual(saved("descent")["skeletons"], 5)
        self.assertEqual(saved("trianglefees")["peak"], ["3/7", "1/7"])
        for i in [1, 2]:
            U = 12 * (3 * i + 1)
            for D in [Q(3, 3 * i + 1), Q(1, i), Q(1, i + 1)]:
                q = int(U * min(((i + 1) * D - 1) / 2, 1 - i * D))
                for t in (q // 2, q):
                    _, S, H, _C = compose(
                        graph(i, True),
                        graph(0, True),
                        [16 * U + t, 10 * U + 2 * t, 12 * U],
                        int(U * D),
                        unit=U,
                    )
                    self.assertEqual(S[-1], (62 + 25 * i) * U + 2 * t)
                    self.assertEqual(H[-1] - S[-1], t)

    def test_redistributions(self):
        from composition.fiftythree.versions import relations

        V = saved("versions")
        for z, panels, threshold in zip(V["panels"], (420, 70), (8, 12)):
            self.assertEqual(len(z["all"]), panels)
            E = relations(z["word"])
            for w, x, m, q in z["all"]:
                self.assertEqual(Counter(w), Counter(z["word"]))
                self.assertEqual(x, (relations(w) ^ E).bit_count())
                self.assertEqual(m == 1, sum(a != b for a, b in zip(w, z["word"])) == 2)
            for cap, disjoint, stats in z["stability"]:
                self.assertTrue(all(p == q for (p, q), n in stats))
                self.assertEqual(sum(r[1] for r in stats), panels)
            for row in z["changes"]:
                if row[1] in ("different", "disjoint"):
                    self.assertEqual(row[3][1:], [threshold, 1])
        q = next(c for c in V["panels"][0]["changes"] if c[:2] == [3, "lost"])
        self.assertEqual(q[3][1:], [12, 3])
        self.assertEqual(q[4][1:], [14, 2])

    def test_service_panels(self):
        from collections import defaultdict

        from composition.fiftythree.queries import outcome
        from composition.fiftythree.versions import relations

        Q0 = saved("queries")
        for z, metrics, worst in zip(
            saved("versions")["panels"],
            Q0,
            [[11, 18, 11, 19, 11, 16], [4, 8, 5, 9, 4, 8]],
        ):
            self.assertEqual([x[5] for x in metrics[-6:]], worst)
            for caps, kind, lies, m, extra, b, coords, n in metrics:
                C = sum(1 << j for j in coords)
                self.assertEqual(C.bit_count(), b)
                pool = defaultdict(list)
                for w, x, h, T in z["all"]:
                    V = outcome(T, [c - 3 for c in caps], kind)
                    y = relations(w) & C
                    pool[y].append(V)
                    if lies:
                        for k in coords:
                            pool[y ^ (1 << k)].append(V)
                self.assertEqual(n, len(pool))
                self.assertTrue(
                    all(set.intersection(*choices) for choices in pool.values())
                )

    def test_third_order_sample(self):
        z = saved("threefees")
        self.assertEqual(len(z["points"]), 71)
        self.assertEqual(
            (z["unit"], max(b - a for d, t, a, b in z["points"])), (120, 12)
        )
        for d, t, a, b in z["points"]:
            self.assertEqual(a, 137 * 120 + 2 * t)
            self.assertEqual(b - a, t)

    def test_public_walsh(self):
        z = saved("hubs")
        self.assertEqual((z["rowclasses"], z["defectclasses"]), (3, 3))
        self.assertEqual(
            z["losses"], [[[0, 1, 0], 589824], [[0, 1, 1], 18432], [[1, -1, 1], 165888]]
        )
        for (grouped, n, labels, trees), fixed, adaptive in zip(
            z["costs"], ((8, 20), (6, 18)), ((6, 11), (4, 8))
        ):
            self.assertEqual(
                [sum(p[t][1] for M, p in labels) for t in range(2)], list(fixed)
            )
            self.assertEqual([d for d, M, T, F in trees], list(adaptive))
            for t, (d, M, T, F) in enumerate(trees):

                def traverse(i, prefix, spent, w, value, T=T, d=d, t=t):
                    node = T[i]
                    if len(node) == 1:
                        self.assertEqual(node[0], value)
                        self.assertLessEqual(prefix, d)
                    else:
                        j, a, b = node
                        v = w[j]
                        traverse(b if v else a, prefix + 1, spent, w, value)
                        if spent < t:
                            traverse(a if v else b, prefix + 1, spent + 1, w, value)

                for U, J in product(
                    combinations(range(4), 2), combinations(range(8), 3)
                ):
                    P = [i in U for i in range(4)]
                    G = {i // 2 for i in J}
                    if U == (0, 3):
                        value = int(not {0, 1} <= G)
                    elif U == (1, 2):
                        value = int(not {2, 3} <= G)
                    else:
                        value = 0
                    w = P + (
                        [i in G for i in range(4)]
                        if grouped
                        else [i in J for i in range(8)]
                    )
                    traverse(0, 0, 0, w, value)

    def test_calendar_renewal(self):
        z = saved("rotations")
        self.assertEqual(len(z["boards"]), 8)
        seen = Counter()
        for B in z["boards"]:
            for P in B["rents"]:
                self.assertEqual(len(P["pairs"]), 18)
                for ids, rate, E, H, start, end in P["pairs"]:
                    for h, b in product(range(1, 6), range(4)):
                        w = sorted((E * h)[:-1] + [11], reverse=True)
                        self.assertEqual(sum(w[:b]) == end[b] - end[0], h >= H[b])
                self.assertEqual(sum(m for g, m, x in P["triples"]), 729)
                for (E, H, changes, types), m, (w, r, S, T) in P["triples"]:
                    self.assertEqual(
                        changes, sum(x % 3 != y % 3 for x, y in pairwise(w))
                    )
                    self.assertEqual(T[-1], 3 * max(E) + T[0])
                    j = H[-1]
                    for h in range(1, 6):
                        self.assertEqual(
                            sum(sorted((E * h)[:-1] + [11], reverse=True)[:3])
                            == T[-1] - T[0],
                            h >= j,
                        )
                    if changes == 2:
                        seen[j] += m
        self.assertEqual(seen, {1: 3312, 2: 2952, 3: 1080, 4: 432})
        for n, q, h, first, penultimate in z["fractional"]:
            self.assertEqual(h, 1 + 3 * n // 2)
            self.assertEqual(Q(q), 2 + Q(1, n))
            self.assertEqual(Q(first), 11 + Q(2, n))
            self.assertLess(Q(penultimate), 13)

    def test_deadline_antichains(self):
        from composition.fiftythree._expiry import JOBS, PAY

        for w, series in enumerate(saved("boxes")):
            for z in series:
                S = z["maximal"]
                l, h = z["range"]
                for edits, returns in z["layouts"]:
                    v = list(range(74))
                    for i, j in edits:
                        self.assertTrue(l <= i <= h and abs(i - j) <= z["radius"])
                        v[i] = j
                    self.assertEqual(sorted(v), list(range(74)))
                    self.assertEqual(
                        [abs(y) - 17 for t, y in returns], [v[i] for i in JOBS]
                    )
                    self.assertEqual(
                        [t - 1 for t, y in returns],
                        [max(v[i] for i in JOBS[:j]) for j in range(1, 17)],
                    )
                for q, j, R, P in S:
                    L = z["layouts"][j][1]
                    self.assertEqual(sorted(R), list(range(16)))
                    self.assertTrue(all(L[i][0] == L[r][0] for i, r in enumerate(R)))
                    paid = [[i, k] for i, k in PAY if L[i][0] > abs(L[R[k]][1]) - 8]
                    self.assertEqual(P, paid)
                    self.assertTrue(
                        all(
                            not q >> k & 1 or (i, k) == (2, 1) and z["forced"]
                            for i, k in paid
                        )
                    )
                for m, repairs in z["minimal"]:
                    self.assertEqual(len(repairs), m.bit_count())
                    self.assertTrue(all(m & ~q for q, *tail in S))
                    for j, k in zip(repairs, [i for i in range(16) if m >> i & 1]):
                        self.assertEqual(m & ~S[j][0], 1 << k)
                    for a, b, g, p in z["intervals"]:
                        self.assertGreater(sum(m >> k & 1 for k in range(a, b + 1)), g)
            self.assertEqual(
                [len(z["minimal"][0][1]) if z["minimal"] else 0 for z in series],
                [2, 3, 5, 6, 8, 0, 0, 0] if w == 2 else [2, 3, 5, 7, 0, 0, 0, 0],
            )

    def test_calendar_scratch(self):
        for series in saved("boxes"):
            for z in series:
                for c, m, j, path, values in z["bills"]:
                    T = z["layouts"][j][1]
                    self.assertEqual(
                        Counter((a, b) for a, b in T),
                        Counter((a, v) for (a, _), (v, k) in zip(T, path)),
                    )
                    charge = 0
                    for i, (a, _) in enumerate(T):
                        live = sum(
                            k for v, k in path[max(0, i - 1) :] if a > abs(v) - 8
                        )
                        pay = [
                            16 - k
                            for v, k in path[max(0, i - 1) : i + 1]
                            if a > abs(v) - 8
                        ]
                        charge += sum(pay)
                        self.assertLessEqual(live + len(pay), c)
                    self.assertEqual(m, charge)
                    self.assertEqual(m, values[j])
                    d = min(16 - row[0].bit_count() for row in z["maximal"])
                    self.assertEqual(
                        m,
                        16 * (2 * d + z["forced"])
                        - (c - 1) * (2 * (d > 0) + z["forced"]),
                    )

    def test_calendar_price_cone(self):
        from composition.fiftytwo.calendar import small

        Z = saved("threecuts")
        self.assertEqual((Z["count"], Z["pairs"], len(Z["misses"])), (1728, 27000, 2))
        S = [(1, {2}), (2, {1, 2, 4}), (1, {4})]
        for a, b, c in [(1, 2, 3), (3, 3, 7), (3, 8, 10), (5, 7, 9)]:
            U, V, J = small(S, {1: a, 2: b, 4: c})
            self.assertEqual(J[0] - U[0] - V[0], min(a, b - a))

    def test_interval_edits(self):
        from composition.fiftythree._cut import bits, source

        groups = saved("compiler")
        for (j, h, S, P), G in zip(source(), groups):
            self.assertEqual((j, h), (G["program"], G["capacity"]))
            for p, z in zip(P, G["cases"]):
                if not z["nested"]:
                    self.assertEqual(z["bills"], [29, 21])
                    self.assertEqual(z["failure"]["blocked"], [34, 35])
                    self.assertEqual(z["failure"]["pairs"], 82728)
                    self.assertEqual(
                        [r[-1] for r in z["failure"]["repairs"]], [51, 51, 51, 52]
                    )
                    continue
                X, Y = z["paths"]
                self.assertEqual(z["width"], len(z["trials"]))
                for l, (V, moves, costs) in enumerate(
                    zip((X, Y), z["exchanges"], z["intermediate"])
                ):
                    for batch, fees in zip(moves, costs):
                        self.assertTrue(len(batch) <= z["width"])
                        for (a, b, u, v), extra in zip(batch, fees):
                            for i in range(a, b + 1):
                                self.assertTrue(
                                    V[i] & u and not V[i] & v and v in S[i][1]
                                )
                                V[i] ^= u | v
                            self.assertEqual(
                                sum(
                                    p[r]
                                    for x, y in zip(V, [0] + V)
                                    for r in bits(x & ~y)
                                ),
                                z["bills"][l] + extra,
                            )
                        self.assertEqual(fees[-1], 0)
                    for x, (n, R) in zip(V, S):
                        self.assertEqual(x.bit_count(), max(0, n - l))
                        self.assertFalse(x & ~sum(R))
                self.assertTrue(all(not y & ~x for x, y in zip(X, Y)))
        self.assertEqual(
            Counter(z.get("width", 0) for d in groups for z in d["cases"][1:]),
            {0: 1, 1: 47, 2: 12, 3: 4},
        )

    def test_erased_incidences(self):
        R = saved("remove")
        self.assertEqual(len(R), 4)
        for z, positive, best in zip(R, [53, 55, 54, 52], [29, 29, 33, 28]):
            self.assertEqual(len(z["deletions"]), 102)
            self.assertTrue(all(sum(x[-1]) for x in z["deletions"]))
            self.assertEqual(max(z["trace"]), 17)
            self.assertEqual(sum(x[3] > 0 for x in z["deletions"]), positive)
            self.assertEqual(max(x[3] for x in z["deletions"]), best)

    def test_all_compiler_pairs(self):
        rows = [z for d in saved("openings") for z in d["cases"]]
        self.assertEqual(len(rows), 64)
        self.assertEqual(
            sum(sum(len(U["sizes"]) for U in t["sides"]) for t in rows), 388
        )
        self.assertEqual(sum(sum(U["cosets"] for U in t["sides"]) for t in rows), 387)
        self.assertEqual(sum(sum(U[2] for U in t["occupancy"]) for t in rows), 377)
        self.assertEqual(sum(t["reachable"][0] for t in rows), 410165328194544)
        for t in rows:
            A, B = t["sides"]
            for i, n in enumerate(t["reachable"]):
                a = A["groups"][min(i, len(A["groups"]) - 1)]
                b = B["groups"][min(i, len(B["groups"]) - 1)]
                R = {(a[x], b[y]) for x, y, k in t["paired"]}
                self.assertEqual(
                    n,
                    sum(
                        z * w
                        for (x, z), (y, w) in product(
                            enumerate(A["sizes"]), enumerate(B["sizes"])
                        )
                        if (a[x], b[y]) in R
                    ),
                )
            for U in [A, B]:
                if not U["distances"]:
                    continue
                for d, D in enumerate(U["groups"], 1):
                    G = [{x} for x in range(len(D))]
                    for x, y, k in U["distances"]:
                        if k <= d:
                            M = G[x] | G[y]
                            for s in M:
                                G[s] = M
                    self.assertEqual(D, list(map(min, G)))
        self.assertEqual(
            rows[5]["reachable"], [4429440, 8668800, 8668800, 8668800, 19814400]
        )

    def test_all_dispatch_paths(self):
        D = saved("dispatch")
        self.assertEqual((len(D["mandatory"]), len(D["optional"])), (40, 20))
        self.assertEqual(D["splits"], [[4, 243], [4, 319], [16, 319], [64, 245]])
        self.assertEqual(sum(m for d, m in D["classes"]), 1010)
        self.assertEqual(sum(d * m for d, m in D["classes"]), 1391)
        F = {tuple(x) for x in D["mandatory"]}
        for q, p in zip(D["advice"], (4, 6)):
            self.assertEqual(q["mass"], 1 << 20)
            for name, expected in [
                ("absolute", [[10, 2], [11, 1]]),
                ("excess", [[0, 4], [1, 2], [p, 1]]),
            ]:
                self.assertEqual([x[:2] for x in q[name]], expected)
                for d, k, V in q[name]:
                    loss = max(
                        min(((x ^ g) & I).bit_count() for x in V)
                        + (n if name == "absolute" else 0)
                        for j, n, I, g in q["rows"]
                    )
                    self.assertEqual(loss, d)
        for j, (W, p, H) in enumerate(saved("installs")):
            if not H[0][1]:
                self.assertTrue(any(199 in t[1] for t in W))
                continue
            L = {(t, i, o) for t, K, R in W for i, o in R}
            self.assertEqual(
                F - L - {q for q in F if q[0] not in [t for t, K, R in W]},
                set(map(tuple, H[0][1][1])),
            )

    def test_deletion_sets(self):
        D = saved("editsets")
        E = saved("seals")
        raw = []
        for row in D:
            U = [[frozenset(map(tuple, s)) for s, *_ in V] for V in row if V]
            if len(U) > 1:
                raw.append(U)
            for V in U:
                for a, b in combinations(V, 2):
                    self.assertFalse(a <= b or b <= a)
        self.assertEqual(len(raw), 8)
        self.assertTrue(all(A == raw[0] for A in raw))
        self.assertEqual([len(x) for x in raw[0]], [1, 1, 2, 8, 10, 24, 28, 12, 1])
        for z, minimum in zip(E["costs"], (19, 99)):
            self.assertEqual(z["all"][-1][:2], [minimum, 1])
            for q, (m, k, groups) in enumerate(z["all"], 1):
                M = {tuple(r) for t, b, h, J, F in groups for r in J}
                self.assertEqual(len(M), m)
                for H in raw[0]:
                    A = [{p for p in V if not z["prefix"] or p[1] < 246} for V in H]
                    self.assertEqual(
                        min(q, min(len(V & M) for V in A)), min(q, min(map(len, A)))
                    )

    def test_maintained_lights(self):
        from composition.fortysix.compiler import graph, plan

        r = saved("eml")
        self.assertEqual(r["size"], [4129, 17679, [[13, 14], [42, 90]]])
        self.assertEqual(sum(n for k, n in r["monitors"]), 1024)
        self.assertFalse(any(c[0][0] == 0 and k <= 3 for (k, v, c), z in r["profiles"]))
        costs = {tuple(k): v for k, v in r["best"]}
        self.assertEqual(
            [costs[(2, n)][0] for n in range(5)],
            [[4, 41], [3, 27], [2, 13], [1, 2], [0, 0]],
        )
        p = plan(past(45, "third")["cases"][1874][1:])
        _, L, E, V = graph(p)
        for i, k, bad, _, reads in r["single"]:
            self.assertEqual(i == 38, bool(bad))
            for (prev, j), conflict in bad:
                self.assertEqual(len(conflict), 2)
                for b, (x, y) in conflict:
                    self.assertEqual(y, dict(E(x))[j])
                    self.assertEqual(prev, (i in dict(E(x))) << i)
                    self.assertEqual(b, (i in dict(E(y))) << i)
        seed = past(50, "eml")["start"][0]
        codes = r["register"]
        self.assertEqual(
            [codes["one"][0], codes["two"][0], codes["three"][:2]],
            [66, 3528, [146, 21504]],
        )
        for z in [
            codes["one"][1],
            codes["two"][1],
            *codes["no_seed"],
            *codes["three"][-2:],
        ]:
            weights = dict(z["weights"])
            peak = []
            flips = []
            for history, (B, *_), (_, _, programs, _) in zip(
                r["histories"], old("eml"), z["programs"], strict=True
            ):
                locate = {}
                for start, w, j in history:
                    x = seed[start]
                    h = start * weights.get(20, 0)
                    steps = 0
                    for i in w:
                        x = dict(E(x))[i]
                        t = weights.get(i, 0)
                        steps += t.bit_count()
                        h ^= t
                    self.assertEqual(x, B[j])
                    self.assertEqual(locate.setdefault(x, h), h)
                    flips.append(steps)
                parts = sorted(
                    tuple(x for x in B if locate[x] == b) for b in set(locate.values())
                )
                depth = {}
                for C, (_, tree) in zip(parts, programs, strict=True):

                    def walk(D, node, n, depth=depth):
                        if not node:
                            self.assertEqual(len(D), 1)
                            depth[next(iter(D))] = n
                            return
                        op, i, *kids = node
                        if op == "ask":
                            for flag, child in zip((True, False), kids, strict=True):
                                side = {
                                    s: x
                                    for s, x in D.items()
                                    if (i in dict(E(x))) == flag
                                }
                                self.assertTrue(side)
                                walk(side, child, n + 1)
                        else:
                            nxt = {s: dict(E(x))[i] for s, x in D.items()}
                            for s, x in D.items():
                                self.assertEqual(
                                    V(x)[2],
                                    V(nxt[s])[2]
                                    + sum(max(0, len(L(x)) - k) for k in (14, 15)),
                                )
                            walk(nxt, kids[0], n)

                    walk({x: x for x in C}, tree, 0)
                peak.extend(depth[B[j]] for _, w, j in history)
            self.assertEqual(flips, z["writes"][2])
            self.assertEqual(
                max(8 * d + n for d, n in zip(peak, flips, strict=True)), z["worst"]
            )
        self.assertEqual(codes["three"][-1]["writes"][:2], [2, 14])

    def test_return_intervals(self):
        a = saved("stock")
        h = a["dates"]
        self.assertEqual(len(h["intervals"]), 45)
        for t, cap, prices, marg in h["menus"]:
            W = []
            for (p, q), n in h["intervals"]:
                self.assertEqual(n, 2)
                dates = set(range(p, q + 1))
                if not t:
                    if cap == 31 and q == 15:
                        dates.clear()
                else:
                    if cap == 31 and (q == 15 or p >= 9):
                        dates.clear()
                    if cap == 32 and p >= 14:
                        dates.clear()
                    if cap == 33 and p == 15:
                        dates.clear()
                    if cap == 31:
                        dates -= {14, 15}
                    if cap == 32:
                        dates.discard(15)
                W.extend([(dates, q)] * n)
            for k, (opt, num, z) in enumerate(prices):
                use = Counter(
                    sum(bool(set(C) & D) for D, b in W)
                    for C in combinations(range(7, 16), k)
                )
                self.assertEqual((opt, num), (max(use), use[max(use)]))
            for d, c, gain in marg:
                self.assertEqual(gain, sum(b not in D and d in D for D, b in W))
        Z = h["vertices"]
        self.assertEqual([x[-1] for x in Z[1][-1][:2]], [6, 8])
        self.assertEqual(Z[1][-1][0][1], Z[1][-1][1][1])

    def test_loan_words(self):
        a = saved("stock")
        H = a["blocked"]
        self.assertEqual(len(H["repairs"]), 45)
        self.assertEqual(
            {(p, q) for _, p, q, *_ in H["repairs"]}, set(combinations(range(6, 16), 2))
        )
        self.assertEqual(sum(r[2] <= 12 for r in H["repairs"]), 21)
        self.assertTrue(all(r[4] == 31 for r in H["repairs"]))
        self.assertEqual(
            H["front"][:4],
            [
                "closed 138192 427347",
                "states 2 18597",
                "states 3 119492",
                "states 5 103",
            ],
        )
        self.assertEqual(min((r[3], r[0]) for r in H["repairs"]), (24, 538))
        p = a["pairs"]
        self.assertEqual(
            [v for k, v in p["orders"]], [90, 0, 3788, 0, 192164, 0, 14698062, 4224]
        )
        self.assertEqual(p["peaks"], [[31, 3432], [32, 792]])
        for report in p["verified"]:

            def value(t, report=report):
                return Counter(
                    {
                        tuple(map(abs, x)): 1 if x[0] * x[1] * x[2] > 0 else -1
                        for x in product(*report["values"][t])
                    }
                )

            def weight(S):
                z = Counter()
                for t in S:
                    z.update(value(t))
                return z

            def col(t, report=report):
                return tuple(frozenset(map(abs, w)) for w in report["values"][t])

            for n, b, order in report["orders"]:
                live = set(report["initial"])
                peak = len(live)
                self.assertEqual(len(order), 16 + 2 * n)
                for I, O in order:
                    self.assertEqual(weight(I), weight(O))
                    self.assertTrue(set(I) <= live)
                    live.difference_update(I)
                    self.assertFalse(live.intersection(O))
                    live.update(O)
                    self.assertEqual(len(live), len(set(map(col, live))))
                    peak = max(peak, len(live))
                self.assertEqual(sorted(live), report["terminal"])
                self.assertEqual(peak, b)

    def test_pair_change_lattice(self):
        q = saved("stockcycles")
        self.assertEqual((q["arcs"], q["unchanged"], q["words"]), (4732, 392, 335))
        L = [i for i in range(-9, 10) if abs(i) not in (4, 7)]
        E = {(x, y) for x in L for y in L if abs(x) != abs(y)}
        C = Counter()
        for seq, pivot, z in q["basis"]:
            self.assertEqual(seq[0], seq[-1])
            row = Counter()
            for u, v in pairwise(seq):
                self.assertEqual(sum(a != b for a, b in zip(u, v, strict=True)), 1)
                if u[0] != v[0]:
                    row[tuple(u)] += 1
                    row[tuple(v)] -= 1
            self.assertEqual(row, Counter({tuple(y): h for y, h in z}))
            self.assertEqual(abs(row[tuple(pivot)]), 1)
            E.remove(tuple(pivot))
            for d in (0, 1):
                for i in L:
                    self.assertEqual(sum(y for t, y in row.items() if t[d] == i), 0)
            C[len(seq) - 1] += 1
        self.assertEqual(C, {4: 123, 5: 40, 6: 4})
        for u, i in q["tree"]:
            self.assertEqual(sum(v[i] == u[i] for v in E), 1)
            E.remove(tuple(u))
        self.assertFalse(E)

    def test_retention_positives(self):
        from composition.fiftythree._warm import scan
        from composition.fiftythree.marks import RATES
        from composition.fortyeight.marks import get, m

        a = saved("marks")
        g = m.prepare()[1][14]
        for group in ("fixed", "full"):
            for mask, (intervals, tested) in a[group].items():
                bounds = [
                    (Q(u) if u != "infinity" else 19, H, c) for u, H, c in intervals
                ]
                responses = {Q(f): H for f, H in tested}
                for u, v in pairwise(bounds):
                    self.assertEqual(responses[u[0]], u[1])
                    self.assertEqual(responses[RATES[RATES.index(u[0]) + 1]], v[1])
                for f, H, paths in bounds:
                    self.assertEqual(
                        [r[0] for r in paths],
                        [
                            j
                            for j, z in enumerate(H)
                            if z >= 0 and (not j or z != H[j - 1])
                        ],
                    )
                    for j, n, t, *_, w in paths:
                        (h, q, money, p, e), _T = scan(g, w, f)
                        self.assertEqual((q, money), (j, H[j]))
                        self.assertLessEqual(h, 18)
                        self.assertFalse(any(z & ~int(mask) for *_, z, u in e))
                        self.assertEqual(Q(t), h)
        z = a["full"]["2"][0]
        self.assertEqual(
            [r[0] for r in z],
            ["1", "3/2", "2", "3", "10/3", "11/3", "5", "6", "7", "infinity"],
        )
        for mask in ("3", "6", "7"):
            self.assertEqual([t[:2] for t in a["full"][mask][0]], [t[:2] for t in z])
        b = saved("unchanged")
        self.assertEqual(
            [sum(row[i] for row in b["masks"]) for i in (2, 3, 4)], [143, 16, 14]
        )
        s = get("marks")[-1][1][-1][-1]
        for p, t, f, w in b["results"]:
            if p == "drop" and f == 0 and t in (1, 2):
                new = w[5][-1]
                self.assertEqual([i for i, x in enumerate(new) if x != s[i]], [9])
                self.assertEqual(new[9], 1544 if t == 1 else 520)
            for c in w:
                if c:
                    row, _tree = scan(g, c[-1], f)
                    self.assertEqual(list(row[:3]), c[1][:3])

    def test_return_projection(self):
        from math import factorial

        from composition.fiftyone.marked import quadratic
        from composition.fiftythree._rings import material

        a = saved("necklaces")
        for n, H, _, p, q in a["range"]:
            h = (n - 1) // 2
            self.assertEqual(sum(m for d, m in H), factorial(n))
            self.assertEqual(H[0], [-h * h, 1 if n % 2 else comb(h + 2, 2)])
            self.assertEqual(H[-1], [comb(n, 2), 1])
            self.assertEqual(q, list(reversed(range(n))))
        _perm, swap, X, Y = a["words"]
        self.assertEqual(sorted(swap), list(range(1, 9)))
        self.assertEqual([swap[v - 1] if v > 0 else -swap[-v - 1] for v in X], Y)

        def classes(t):
            return min(
                tuple(u == v for i, u in enumerate(w) for v in w[:i])
                for k in range(len(t))
                for w in [t[k:] + t[:k]]
            )

        for common, (A, B, C) in a["bases"]:
            for d, marks, J in [(7, [(4 if common else 5,), ()], A), (8, [(), ()], B)]:
                x, y = material((1, 0), marks, common)
                data = Counter()
                for w, z in ((x, 1), (y, -1)):
                    for t, v in quadratic(w, d).items():
                        if len(t) == d:
                            data[classes(t)] += z * v
                self.assertEqual(
                    data, Counter({classes(t): v * (4 if d == 7 else 1) for t, v in J})
                )
        _K, changes, coefs = a["independent"]
        self.assertEqual(sum(r[4] * k for r, k in zip(changes, coefs, strict=True)), -8)
        self.assertTrue(all(x[-1] for x in changes))

    def test_stabilizations(self):
        from composition.fiftythree._markov import close, move, point, stabilize

        a = saved("stabilize")
        self.assertEqual(sum(v for _, v in a["types"]), 192)
        self.assertEqual([sum(v[k] for v in a["rows"]) for k in (-2, -1)], [240, 320])
        for x, last, sign, k, log, W in a["examples"]:
            top0, g = point(tuple(x), 4, last)
            T, b = stabilize(top0, g, sign)
            top, w = move(T, b, (5, -2, 1, -2, 3))
            self.assertEqual(list(top), log[0])
            self.assertEqual([list(u) for u in close(top, w)[0]], W)
        # Any number of terminal crossings of either sign. Keep all starts.
        for last in (False, True):
            x = (1, -2, 3, -3, -1, 2)
            for signs in product((-1, 1), repeat=4):
                t, w = point(x, 3, last)
                for k in signs:
                    t, w = stabilize(t, w, k)
                words, _perm, rels = close(t, w)
                self.assertEqual(words, [(1, -2, -1, 2)] * (1 + 4 * int(last)))
                self.assertEqual(len(rels), 4 * (not last))

    def test_phase_fibres(self):

        from composition.fiftythree.rootmarks import recover

        data = saved("rootmarks")
        for n, total, hist, sizes, lost in data["rows"]:
            num = sum(n // s for s in range(1, n) if n % s == 0)
            fam = sum(n % s == 0 for s in range(1, n))
            self.assertEqual(total, (1 << n) - num + fam)
            self.assertEqual(dict(hist)["unique"], (1 << n) - num)
        # Rotate actual integer paths and measure the squared gap lengths.
        for n in (3, 7, 9):
            buckets = {}
            for start in range(1, (1 << n) + 1):
                w = ()
                for _ in range(n):
                    w += (start % 2,)
                    start = (start * (1 + 2 * start % 4) + start % 2) // 2
                t = []
                for j in range(n):
                    pos = [k for k in range(n) if w[(j + k) % n]]
                    t.append(
                        sum(
                            (v - u) ** 2
                            for u, v in zip(pos, pos[1:] + pos[:1], strict=True)
                        )
                    )
                buckets.setdefault((tuple(t), sum(w)), set()).add(w)
            self.assertEqual(sum(map(len, buckets.values())), 1 << n)
            for (p, s), B in buckets.items():
                self.assertEqual(set(recover(p, s)), B)
        key, *cases = data["first"]["back"]
        for w, r in cases:
            s = sum(w)
            G = lambda a, s=s: (
                sum(2**j * 3 ** sum(a[j + 1 :]) for j, v in enumerate(a) if v) % 3**s
            )
            self.assertEqual(G(w[1:] + w[:1]), key[1])
            self.assertEqual(G(w), r)

    def test_depth_bound(self):
        from pathlib import Path

        f = Path("composition/fiftythree/_loans.json")
        z = json.loads(f.read_text())
        rows = saved("stock")["blocked"]["repairs"]
        demand = saved("stockdepth")
        self.assertEqual(len(rows), len(z["words"]))

        def product_row(i):
            return Counter(
                {
                    tuple(map(abs, p)): 1 if p[0] * p[1] * p[2] > 0 else -1
                    for p in product(*z["values"][i])
                }
            )

        for i, a, b, k, h, end in rows:
            pending = Counter()
            W = z["words"][str(i)]
            self.assertEqual(len(W), 2 * k)
            self.assertEqual(W[:21], z["words"]["538"][:21])
            for t, n, x, y, u in W:
                left, right = (x, y) if n == 2 else (y, u)
                target = u if n == 2 else x
                d = product_row(left)
                d.update(product_row(right))
                self.assertEqual(d, product_row(target))
                pending[target] += 1 if n == 2 else -1
                self.assertGreaterEqual(pending[target], 0)
            self.assertFalse(any(pending.values()))
        self.assertIn([538, 8, 9, 24, 31, 0], rows)
        for k, r in demand.items():
            n = sum(i for _, i in r["classes"])
            self.assertEqual(len(r["layers"]), 2 * int(k) - 20)
            self.assertEqual(n, sum(d[1] for d in r["layers"]))
            self.assertEqual(n, r["layers"][-1][2])
            self.assertEqual(
                [x[0] for x in r["layers"]], list(range(21, 2 * int(k) + 1))
            )
            for x, y in zip(r["layers"], r["layers"][1:]):
                self.assertTrue(all(i <= j for i, j in zip(x[2:], y[2:], strict=True)))
        self.assertEqual(
            demand["23"]["layers"][-1][:5], [46, 0, 102363195, 15405973389, 4486358241]
        )

    def test_lookahead(self):
        from composition.fiftythree._ties import simulate
        from composition.fortysix.common import get
        from composition.fortysix.compiler import graph, plan

        a = saved("lookahead")
        self.assertEqual(a["first"], [11] * 3)
        self.assertEqual([len(x) for x in a["totals"]], [19, 13, 13])
        b = saved("smooth")
        for j in (19, 33, 25, 295, 2500, 2465):
            edits = get("third")["cases"][j][1:] if j < 1952 else b["sources"][j - 1952]
            g = graph(plan(edits))
            for k, rule in enumerate(
                ("plain", "plain", "first", "first", "bit", "pay", "all")
            ):
                q, _, path = simulate(
                    g, 11, rule, d=11 if k == 1 else 6, lazy=k == 3, read=True
                )
                w, n, e, R, _O, _h, c, p = b["rows"][j][9][k]
                self.assertEqual(
                    q, [w, c >= 0, b["paths"][p], c if c >= 0 else None, n, e]
                )
                if k in (0, 1, 4):
                    self.assertEqual(
                        R, sum(1 << (i - 19) for i in {v for _, v in path})
                    )
            for f in g[1:]:
                f.cache_clear()
        self.assertEqual(sum(r["possible"] for r in b["groups"]), 1475)
        for i, g in enumerate(saved("focus")["groups"]):
            self.assertEqual(g[3]["success"], b["groups"][i]["possible"])
            self.assertEqual(g[3]["initial"], 0)
            self.assertLess(g[3]["edges"], g[14]["edges"])

    def test_forest_response(self):
        from math import prod

        from composition.fiftythree._forests import OPEN, synthesize, unrank
        from composition.fortysix.compiler import graph

        a = saved("forests")
        D = a["index"]

        def value(j):
            q = unrank(j)
            h = 0
            for z, k in zip(D["layers"], D["orders"][0][2], strict=True):
                h = z[h][q[k]]
            return D["answers"][h]

        self.assertEqual(len(D["orders"]), 120)
        self.assertEqual(len(D["answers"]), 459)
        self.assertEqual(sum(len(y) * len(y[0]) for y in D["layers"]), 35901)
        self.assertEqual(prod(a["axes"]), 1488375)
        self.assertEqual(a["layers"][-1][1], 116820)
        self.assertEqual(len(a["observer"]["possible"]), 7)
        for j, R in zip(saved("focus")["ids"], saved("smooth")["rows"], strict=True):
            X = value(j)
            self.assertEqual(min(X) or 999, R[4])
            self.assertEqual(
                sum(1 << (i - 19) for i, h in zip(OPEN, X, strict=True) if 0 < h < 255),
                R[5],
            )
        for i, h, n, rows in a["observer"]["pairs"]:
            P, Q = rows
            self.assertFalse(set(P[-1]) & set(Q[-1]))
            self.assertEqual(
                [j for j, (u, v) in enumerate(zip(P[1], Q[1], strict=True)) if u != v],
                [i],
            )
            for j, u, m, S in rows:
                self.assertEqual(value(j), m)
                self.assertEqual(
                    [
                        x
                        for x, w in zip(OPEN, m, strict=True)
                        if w < 255 and w - min(m) < h
                    ],
                    S,
                )
        for j in (9990, 113433, 538683):
            F, L, E, V = graph(synthesize(unrank(j)))
            self.assertEqual([i for i, y in E(F)], list(OPEN))
            self.assertEqual([min(255, V(y)[2] + 1) for i, y in E(F)], value(j))
            for f in (L, E, V):
                f.cache_clear()

    def test_forest_frontier(self):
        from composition.fiftythree._forests import identify, number
        from composition.fortysix.compiler import model, plan
        from composition.thirtythree.compiler import replay

        a = saved("forests")
        known = []
        for r in saved("radii"):
            t = plan(r["edits"])
            self.assertEqual(t["ops"], r["program"]["ops"])
            self.assertEqual(number(identify(t)), r["index"])
            ops, F, _, uses = model(t, 0)
            for q, n, P, R, X, Y in r["cases"]:
                replay(t, P)
                self.assertGreater(n, 0)
                self.assertEqual(q, R)
                m = F
                for i, x, y in zip(P + [0], X, Y, strict=True):
                    live = sum(k for k, u in uses.items() if not k & m and u & (m | 1))
                    self.assertLessEqual(live.bit_count(), 17)
                    self.assertEqual((x & ~live) | (y & ~x) | (x & ops.get(i, 0)), 0)
                    self.assertEqual(
                        [x.bit_count(), y.bit_count()],
                        [max(0, live.bit_count() - k) for k in (14, 15)],
                    )
                    if i:
                        self.assertFalse(ops[i] & m)
                        m ^= 1 << i
                self.assertEqual(m, 0)
                for k, S in enumerate((X, Y)):
                    self.assertEqual(sum(t.bit_count() for t in S), q[k])
                    self.assertEqual(
                        sum((x & ~y).bit_count() for x, y in zip(S, [0] + S)), q[2 + k]
                    )
                known.append([len(r["edits"]), q])
        for d, _, _, _, _, _, bad, P in a["radius"]["tables"]:
            A = list(map(list, {tuple(q) for m, q in known if m <= d}))
            self.assertEqual(
                P,
                sorted(
                    [
                        q
                        for q in A
                        if not any(
                            t != q and all(x <= y for x, y in zip(t, q, strict=True))
                            for t in A
                        )
                    ]
                ),
            )
        self.assertEqual(
            a["radius"]["tables"][-1][-1], [[48, 24, 8, 6], [49, 23, 8, 5]]
        )

    def test_all_winners(self):
        import numpy as np

        from composition.fiftythree._forests import OPEN, expand, synthesize, unrank
        from composition.fiftythree._ties import simulate
        from composition.fortysix.compiler import graph

        D = expand(saved("forests")["index"])
        S = set(np.flatnonzero(D.min(1) == 72))
        self.assertEqual(len(S), 180)
        for h, l, F, A, J, p, q, B, checks in saved("templates"):
            self.assertEqual(len(checks), 45)
            self.assertEqual(len(p), 21)
            self.assertEqual(len(q), 17 + l)
            for i, n, s in checks:
                S.remove(i)
                self.assertEqual(len(s), 11 - l)
                self.assertEqual(s[0], 12)
                self.assertLessEqual(max(s), 13)
                self.assertEqual(
                    [g for g, v in zip(OPEN, D[i], strict=True) if v == 72],
                    [20, 22, 46, 47] if h == 0 else [23, 26, 39, 40],
                )
        self.assertFalse(S)
        a, b, c = saved("walks")
        self.assertEqual(a["n"], b["n"] + c["n"])
        for j, r in enumerate(a["policies"]):
            self.assertEqual(r["seen"], 116820)
            self.assertEqual(r["first"] + r["after"], r["on_time"])
            self.assertEqual(r["on_time"], sum(n * k for k, n in r["regrets"]))
            self.assertEqual(r["prior"][0], [114120, 113475][j])
            for w in r["samples"] + r["prior"][2]:
                k = w[0]
                G = graph(synthesize(unrank(k)))
                # Once the opening is fixed the eligibility of any tested
                # child is independent of the order of its viability probes.
                for z, d in enumerate((8, 12)):
                    gate = w[6 + 8 * z]
                    x = next(y for i, y in G[2](G[0]) if i == gate)
                    q = simulate((x, *G[1:]), d, "plain", d, lazy=True)[0]
                    self.assertTrue(q[1])
                    self.assertEqual(q[3] + 1, w[2 + 8 * z])
                for f in G[1:]:
                    f.cache_clear()

    def test_tangencies(self):
        import mpmath as mp

        from composition.fiftythree._bounds import I, band

        for a, b in [(-55, -2), (-2, 3), (7, 49)]:
            x, y = Q(a, 23), Q(b, 23)
            z = band(x, y)
            for w in [x, y, (x + y) / 2]:
                for t, v in [
                    (z**2, w * w),
                    (z * z, w * w),
                    (z * z + z, w * w + w),
                    (5 - z, 5 - w),
                ]:
                    p, q = t.report(35)
                    self.assertLessEqual(p, 10**35 * v)
                    self.assertGreaterEqual(q, 10**35 * v)
                if a * b > 0:
                    p, q = (1 / z).report(35)
                    self.assertLessEqual(p, 10**35 / w)
                    self.assertGreaterEqual(q, 10**35 / w)
        with self.assertRaises(AssertionError):
            1 / I.from_number(0)
        data = saved("tangencies")
        self.assertEqual(len(data), 6)
        self.assertEqual(
            [len(x["outer"]["triples"]) for x in data], [13, 9, 9, 22, 20, 14]
        )
        self.assertEqual([x["w"][0] // 10**30 for x in data], [7, 7, 8, 3, 3, 3])
        for r in data:
            self.assertEqual(r["w"][1], r["w"][0] + 1)
            self.assertGreater(r["endpoints"][0][0], 0)
            self.assertLess(r["endpoints"][1][1], 0)
            self.assertLess(r["derivative"][1], 0)
            self.assertTrue(all(k[1] < 0 < q[0] for k, q in r["obstruction"]))
            self.assertGreater(min(r["inner"][1][0]), 0)
            self.assertTrue(all(z[0] > 0 for a, b, z, t in r["inner"][1][1]))
            with mp.workdps(90):

                def real(v):
                    return mp.mpf(v.numerator) / v.denominator

                def boundary(a):
                    return (1 - a * a + 2j * a) / (1 + a * a)

                def point(a, b):
                    return (
                        mp.sqrt(a + mp.mpf(".5")) + 1j * mp.sqrt(b + mp.mpf(".5"))
                    ) / mp.sqrt(a + b + 2)

                T = [boundary(real(Q(q))) for q in r["inner"][0]]
                w = real(Q(r["w"][0], 10**30))
                for i, k, d in product([0, 1], repeat=3):
                    a = r["m"] + i * w
                    y = r["n"] + k * w
                    for b in (0, y):
                        p = point(a + d * y, b)
                        for j, z in enumerate(T):
                            self.assertGreater(mp.im((p - z) / (T[(j + 1) % 3] - z)), 0)
            if r["n"] == 15:
                self.assertEqual(r["rational"]["possible"], [])
                self.assertEqual(
                    [(i, j) for i, j, h, x in r["arcs"] if h[0] <= 0], [(1, 4)]
                )
            else:
                x, y = r["rational"]["conjugate"]
                self.assertLess(x[1], 44 * 10**24)
                self.assertGreater(y[0], 6600 * 10**24)

    def test_wheel(self):
        import mpmath as mp

        from composition.fiftythree.wheel import REFS

        w = saved("wheel")
        with mp.workdps(93):

            def terminal(r, k):
                s = [mp.mpf(0)] * 4
                d = mp.mpf(0)
                for i, a in enumerate(r):
                    b = r[i - 1]
                    p = mp.sqrt(a * b / (1 + a + b))
                    s[i] += p / (1 + a)
                    s[i - 1] += p / (1 + b)
                    if i in (0, 3):
                        d += p * (1 + (k == 0 and i == 0)) / (a + b)
                return d + s[3] * (sum(s[:3]) + (s[k] if k is not None else 0)) / sum(s)

            def compare(v, r):
                self.assertLess(r[0], v * 10**46)
                self.assertGreater(r[1], v * 10**46)
                self.assertEqual(r[0] + 1, r[1])

            compare(terminal([mp.mpf(1), 1 / mp.phi] * 2, 1), w["opposite"])
            self.assertTrue(mp.almosteq(terminal([mp.mpf(4)] * 4, 0), mp.mpf(31) / 30))
            for j, r in enumerate(w["maxima"]):
                v = [mp.mpf(x) for x in REFS[j]]
                compare(
                    terminal(
                        [t / (1 - t) if t != 1 else mp.mpf("1e150") for t in v],
                        0 if j else None,
                    ),
                    r["bound"],
                )
                self.assertEqual(sum(Q(n, 1 << a) for a, k, n in r["hist"]), 1)
                self.assertEqual(r["leaves"], [502311, 57533][j])
                self.assertGreater(min(r["diagonal"]), 1)
                self.assertGreater(r["lower"], r["peak"])
        self.assertLess(w["maxima"][0]["bound"][1], w["target"]["degree"][0] * 10**22)
        self.assertLess(w["opposite"][1], w["target"]["opposite"][0] * 10**22)
        self.assertGreater(
            w["maxima"][1]["bound"][0], w["target"]["opposite"][1] * 10**22
        )

    def test_fox_derivatives(self):
        from composition.fiftythree._fox import bank

        K, A, _ = bank()
        d = saved("slopes")
        self.assertEqual([x["level"] for x in d], [90, 91, 92, 98, 99, 100])
        self.assertEqual(len({tuple(x["direction"]) for x in d[3:]}), 1)
        for r, s in zip(d, saved("foxfaces")["active"], strict=True):
            self.assertEqual(r["tie"], s["tied"])
            self.assertTrue(max(r["withheld"]) < 0 < r["first"])
            H = list(map(int, s["point"]))
            y, z = (Q(b, H[0]) for b in H[1:])

            def val(i, x, t):
                a, b, c = (K + A)[i + 18]
                return int(a) + int(b) * x + int(c) * t

            def price(x, t, r=r):
                return max(abs(val(i, x, t)) for i in r["tie"]) / abs(val(-10, x, t))

            x, t = [Q(b, 10**21) for b in r["direction"]]
            g = Q(r["radius"], 10**21)
            self.assertEqual(max(abs(x), abs(t)), 1)
            w = price(y + g * x, z + g * t) - price(y, z)
            self.assertLess(abs(w - Q(r["gain"], 10**21)), Q(1, 10**19))
            h = Q(1, 10**24)
            slope = (price(y + h * x, z + h * t) - price(y, z)) / h
            self.assertLess(abs(slope - Q(r["first"], 10**21)), Q(1, 10**17))

    def test_tolls(self):
        from itertools import pairwise
        from math import perm

        from composition.fiftythree._meter import dist
        from composition.fiftythree._service import instances

        result = saved("tolls")
        self.assertEqual(result[:2], result[2:])
        graphs, _ = instances()
        for panel, item in enumerate(result[:2]):
            G, orig, seed, x, y, _ = graphs[panel]
            T = orig - seed
            V = sorted(set(G) - T)
            self.assertEqual(json.loads(json.dumps(V)), item["sites"])
            S = {i: set(U) for A, U in item["patterns"] for i in A}
            self.assertEqual(sorted(S), list(range(214)))
            self.assertEqual(sum(map(len, S.values())), [453, 98][panel])
            self.assertEqual(len(item["patterns"]), [8, 3][panel])
            self.assertEqual(len(item["witness"]), [20, 4][panel])
            self.assertEqual(len(set(item["witness"])), len(item["witness"]))
            for enabled, path in enumerate(item["paths"]):
                H = [(i, tuple(o), k) for i, o, k in path]
                self.assertIn(H[0], seed)
                self.assertIn(H[-1], T)
                self.assertFalse(T.intersection(H[:-1]))
                walk = iter(H)
                self.assertTrue(
                    all(v in walk for v in [x, *(V[i] for i in item["witness"])])
                )
                m = Counter((a, b) for a, b in pairwise(H) if b not in G[a])
                self.assertEqual(
                    m, Counter({(x, y): 1, (y, x): enabled * len(item["witness"]) // 2})
                )
            first = item["start"]
            # Count all words with two marked legs among three edges,
            # without constructing matching types.
            self.assertEqual(
                sum(
                    len(S[k] - {i, first})
                    for i in S[first]
                    for k in range(214)
                    if k not in (first, i)
                ),
                item["match"][1][2],
            )
            for k in range(214):
                b = dist(213, k, *item["match"])
                self.assertEqual(sum(b), perm(213, k))
                self.assertEqual(
                    max(i for i, v in enumerate(b) if v),
                    min((k + 1) // 2, [10, 2][panel]),
                )
            self.assertEqual(item["selected"]["2"][1], [15434, 10437][panel])
            self.assertEqual(
                sum(n for (k, g, r), n in item["both"] if g), [10578, 8828][panel]
            )
            for k, log in item["meters"]:
                self.assertEqual(log[0][-1], 1 + k * len(item["patterns"]))
                self.assertEqual(log[1][-1] - log[0][-1], [7, 3][panel])

    def test_toll_paths(self):
        from heapq import heappop, heappush

        from composition.fiftythree._service import instances

        graphs, _ = instances()
        for (G, orig, seed, x, y, _), item in zip(
            graphs[:2], saved("tolls")[:2], strict=True
        ):
            T = orig - seed
            V = sorted(set(G) - T)
            free = {v[1] for v in orig} | {y[1]}
            other = {a for a in V if a[1] not in free}

            def trial(goals, setup, price, turn, G=G, T=T, x=x, y=y, other=other):
                # Full physical graph and explicit payments. Start at the
                # registered receipt and remember licence and inventory.
                Q = [(0, y, False, False, 0)]
                seen = {(y, False, False, 0): 0}
                while Q:
                    cost, u, paid, used, k = heappop(Q)
                    if u in T:
                        if k == len(goals):
                            return cost
                        continue
                    if seen[u, paid, used, k] < cost:
                        continue
                    for v in G[u] | {x} if u == y else G[u]:
                        r = (u, v) == (y, x)
                        h = v in other
                        e = (
                            cost
                            + 1
                            + (setup * (not used) + turn) * r
                            + price * (not paid) * h
                        )
                        key = (
                            v,
                            paid or h,
                            used or r,
                            k + int(k < len(goals) and v == goals[k]),
                        )
                        if e < seen.get(key, e + 1):
                            seen[key] = e
                            heappush(Q, (e, *key))
                raise AssertionError

            maxlist = [V[k] for k in item["witness"][1:]]
            t = V[next(i for i, k, a, q in item["second"] if k == 1)]
            for goals in [[x], [t], [x, t], [t, x], [t, t], [x, x, y, x], maxlist]:
                base = trial(goals, 1000, 0, 0)
                freecost = trial(goals, 0, 0, 0)
                n = base - freecost
                charge = 0 if all(a[1] == y[1] for a in goals) else 1
                for a, p, q in ((0, 3, 1), (3, 7, 0), (2, 0, 3), (0, 0, 2)):
                    self.assertEqual(
                        trial(goals, a, p, q),
                        base + charge * p - max(0, n * max(0, 1 - q) - a),
                    )

    def test_orders(self):
        from composition.fiftythree._priority import assemble
        from composition.fiftythree.orders import features, first

        A = saved("orders")
        C = A["classes"]
        T = features(C, 108)
        self.assertEqual(len(set(T)), 66)
        self.assertEqual(len(set(T[:54])), 48)
        self.assertEqual(len(C), 979)
        self.assertEqual(len({(v[3], v[4]) for v in C}), 979)
        self.assertEqual(len({t[0] for t in C}), 915)
        self.assertEqual(A["mark"]["profiles"], [652, 169])
        self.assertEqual(len(A["mark"]["triples"]), 143)
        self.assertEqual(A["marked"]["minimal"], [1, 108, 5706, 85006, 37868, 1232])
        for a, b, c in A["mark"]["triples"]:
            self.assertEqual([C[a][0] - C[i][0] for i in [b, c]], [12, 42])
        S = A["mark"]["special"]
        self.assertEqual(S.bit_count(), 18)
        for t in C:
            a, b = t[3:5]
            self.assertTrue(a == b or (a * b == 0 and (a | b) & ~S == 0))
        for i, j in product(range(54), repeat=2):
            self.assertEqual(T[i] & T[j + 54], T[j] & T[i + 54])
        self.assertEqual(sum(first(T[i]) != first(T[i + 54]) for i in range(54)), 18)
        for table in (A["plain"], A["marked"]):
            self.assertEqual(
                sum(h * c for h, c in table["sizes"]),
                sum(c for i, c in table["states"]),
            )
        G, _B, _W, _active, _P, K, _X = assemble()
        for seed, paths in A["paths"]:
            self.assertEqual(len(paths), 18)
            for path in paths:
                u, v, w = [(i, tuple(o), j) for i, o, j in path]
                self.assertEqual(u[0], seed)
                self.assertNotIn(w, G[u])
                self.assertIn(v, G[u] & G[w])
        for s in range(54):
            self.assertEqual(bool(S >> s & 1), K[s][-1] == 12)
        z = saved("simplicial")
        self.assertEqual(
            z["orderSets"],
            [
                [108, 108],
                [5706, 5706],
                [86590, 85006],
                [42698, 37868],
                [1364, 1232],
                [0, 0],
            ],
        )
        self.assertEqual(z["physical"][1][-1], 136466)
        self.assertEqual(z["stableTest"], 979 * 108)

    def test_order_prices(self):
        from composition.fiftythree._priority import assemble
        from composition.fiftythree.orders import features, first

        a = saved("ordercost")
        c = saved("orders")["classes"]
        _G, _B, _W, L, _P, _K, _Y = assemble()
        T = features(c, 108)
        self.assertEqual(a["cost"], 13)
        self.assertEqual(a["affected"], 40**9)
        self.assertEqual(a["prefixChoices"], 18**9)
        for p, q, t in zip(L, a["shift"], a["edits"], strict=True):
            z = list(p)
            for i in t:
                z[i], z[i + 1] = z[i + 1], z[i]
            self.assertEqual(z, q)
            self.assertLess(z.index(19), min(z.index(0), z.index(26)))
        self.assertEqual([41041 - c[k][0] for k in a["changed"]], [26638, 26650, 26680])
        for i, j in enumerate(a["separation"]):
            self.assertGreater(c[first(T[j])][0], c[first(T[i] & T[j])][0])
        for k, r in enumerate(["plain", "marked"], 1):
            b = a[r]
            self.assertEqual(b["graphs"], len(b["table"]))
            self.assertEqual(sum(n for k, n in b["costs"]), b["graphs"])
            self.assertEqual(
                b["bills"], list(map(sum, list(zip(*b["table"], strict=True))[2:]))
            )
            self.assertEqual(b["bills"][3], (120 * k) ** 9)
            self.assertEqual(b["costs"][-1], [70, 1])
            self.assertEqual(b["bills"][0], [18136, 9285632][k - 1])
        self.assertEqual([h for p, t, h in a["split"]], [25237, 25237, 26677, 26389])

    def test_minimum_representatives(self):
        from composition.fiftythree._priority import prices
        from composition.fiftythree.multiplicity import named

        z = saved("multiplicity")
        self.assertEqual(len(z["classes"]), 24)
        self.assertEqual(len(z["witnesses"]), 29)
        for s, c, n in z["witnesses"]:
            self.assertEqual(named(s), (c, n))
        D = prices()[1]
        # Independent labelled assignment of the two symbols to nonempty
        # classes. Check every exact support with at most two labels.
        for n in (54, 108):
            table = z["bySize"][int(n == 108)]
            self.assertEqual([r[0] for r in table], [comb(n, k) for k in range(1, 10)])
            self.assertEqual(
                sum(r[1] for r in table), 372529011460 if n == 54 else 315373278935680
            )
            H = Counter()
            for i, j in combinations(range(n), 2):
                v = [a[0] - b[0] for a, b in zip(D[i % 54], D[j % 54], strict=True)]
                if max(v) > 0 > min(v):
                    p = 1 << v.count(0)
                elif not min(v) and not max(v):
                    p = 510
                elif min(v) == 0 or max(v) == 0:
                    p = (1 << v.count(0)) - 1
                else:
                    p = v.count(min(v, key=abs))
                H[p] += 1
            self.assertEqual(
                [sum(h * k for h, k in H.items()), H[1], max(H)], table[1][1:]
            )

    def test_graph_frames(self):
        from composition.fiftythree._frames import (
            FRAMES,
            MENU,
            basis,
            direct,
            expand,
            hot,
            key,
            physical,
            product_vector,
        )
        from composition.fiftythree.pencils import solve

        a = saved("unseen")
        self.assertEqual(a["training"], [43745, 1517, 28800, 668])
        self.assertEqual([x["distinct"] for x in a["families"]], [37632, 95312])
        for r in a["families"]:
            self.assertEqual(sum(m * t for m, t in r["multiplicities"]), r["queries"])
            self.assertEqual(sum(t for (c, h, m), t in r["orbits"]), r["distinct"])
            self.assertEqual(
                2 * sum(t for (_, h, _, _), t in r["truth"] if h), r["queries"]
            )
        for j, h in product(range(len(MENU)), range(2)):
            X = physical((2 * j + h) * FRAMES + 317, True)
            S = basis(X)
            self.assertEqual(set(S), set(basis(expand(key(S)))))
            self.assertEqual(hot(X), len(set(MENU[j])) == 1)
            self.assertEqual(product_vector(X[2]), not h)
            self.assertEqual(direct(S), not h)
            self.assertEqual(solve(X)[0] is None, bool(h))
            # The same subspace may be sent without its tested label.
            X[2] ^= X[1]
            self.assertEqual(direct(basis(X)), not h)

    def test_joint_panels(self):
        from composition.fiftythree.pencils import FULL, eqs, planes, quad, solve, units

        d = saved("pencils")
        a = d["globalTest"]
        self.assertEqual(a["blockers"], 105)
        self.assertEqual(len(a["unresolvedByNine"]), 168)
        self.assertTrue(all(quad(v) == 10 for v in a["unresolvedByNine"]))
        self.assertEqual(len(a["minCases"]), 280)
        for mask in a["minCases"]:
            t = units(FULL ^ mask)
            self.assertEqual(len({x ^ y for x, y in combinations(t, 2)}), 15)
            self.assertEqual(sum(p & mask == 0 for p in planes()), 2)
        for group, n, k, t in [
            ("old", 29625, 2, 3),
            ("new", 84, 5, 104),
            ("together", 29709, 5, 22),
        ]:
            v = d[group]
            self.assertEqual((v["n"], v["first"], len(v["winners"])), (n, k, t))
            self.assertEqual(v["obstructions"][2][1], n)
            for m, x, c, y in v["controls"]:
                self.assertEqual(len(units(m)), v["controls"].index([m, x, c, y]))
                self.assertTrue(
                    all((u & c).bit_count() % 2 == u >> 16 for u in eqs(x, m))
                )
            _, _, _, m, _, x, slots = v["obstructions"][2]
            L = list(eqs(x, m))
            self.assertEqual(reduce(xor, (L[i] for i in slots)), 65536)
            self.assertIsNone(solve(x, m)[0])
        self.assertEqual(
            [units(m) for m in d["old"]["winners"]], [[6, 9], [6, 15], [9, 15]]
        )

    def test_paid_recency(self):
        z = saved("metasearch")
        s = saved("stackcurve")
        p = saved("metacontrol")
        self.assertEqual(p["legacy"][0][4][0][4:6], [3127, 2962])
        self.assertEqual(p["legacy"][0][4][1][4:6], [3094, 2933])
        self.assertEqual(len(z["runs"]), 200)
        for lane, mode, b, k, U, ns in z["runs"]:
            r = dict(zip(z["fields"], U, strict=True))
            self.assertEqual(len(ns), 3)
            self.assertGreater(min(ns), 0)
            self.assertEqual(r["approvals"] * 2, r["queries"])
            if mode <= 1:
                continue
            self.assertLessEqual(r["capacity"] * (9 + k) + r["fee"] + 128, b)
            self.assertEqual(r["queries"], r["hits"] + r["misses"])
            if mode == 4:
                aux = next(y for y in p["legacy"] if y[0] == b)
                self.assertEqual([r["entries"], r["decrements"]], aux[1:3])
                self.assertEqual(r["hotHits"], 0)
            if mode in (7, 8):
                self.assertEqual(r["shadow"], r["queries"])
        self.assertEqual(s[1]["curves"]["quarter"]["runs"], [[0, 36, 0], [37, 2331, 1]])
        self.assertEqual(s[2]["curves"]["quarter"]["runs"], [[0, 6, 0], [7, 2331, -1]])
        for t in s[1:3]:
            for cap, k, n, q, u, v, w, c, H in t["tables"]:
                self.assertEqual(sum(max(a, b) for _, a, b, *_ in H), w)
                self.assertTrue(all(w == cost[0] + cost[6] for cost in c))
                self.assertEqual(sum(a for _, a, *_ in H), c[0][0])
                self.assertEqual(sum(b for _, _, b, *_ in H), c[1][0])
        h, c = p["stress"]["words"]
        self.assertEqual(len({w[1] for w in h + c}), 97)
        for n, L in p["stress"]["counts"]:
            self.assertEqual([v[0] for v in L[:4]], [4023 * n, 1006 * n, 0, 0])

    def test_correction_prices(self):
        import numpy as np

        d = saved("rigidboxes")
        self.assertEqual(d["cycles"], [[[5, 4], [6, 12]], [[11, 12], [12, 244]]])
        self.assertEqual(sum(v for _, v in d["swap"][0][0][-1]), 444)
        self.assertEqual([len(v) for v in d["swap"][0]], [5, 4])
        self.assertEqual(d["upper"][0], [[0, 168], [1, 48]])
        a = np.array(d["upper"][1])
        for x, y in product(range(16), repeat=2):
            u, v = [np.array([(b >> i) & 1 for i in range(4)]) for b in (x, y)]
            r = ((a[:, 0] @ u) * (a[:, 1] @ v)) @ a[:, 2]
            r[0] += u[1] * v[2]
            self.assertTrue(
                np.array_equal(r.reshape(2, 2), u.reshape(2, 2) @ v.reshape(2, 2))
            )
        self.assertTrue(all(k == b for m, k, b, v in d["upper"][2] if m <= 7))
        self.assertTrue(
            all(
                s >= 0 and (s or (u == v == 1 or u == v == 4 and mask == 15))
                for u, v, s, mask, _, _ in d["blocks"]
            )
        )

    def test_exterior_obstructions(self):
        import numpy as np

        from composition.fiftythree.rigidboxes import mixed

        z = saved("eight")
        self.assertEqual(len(z["patterns"]), 5)
        for p, q, C in z["patterns"]:
            self.assertEqual(p + q + len(C), 8)
            self.assertEqual(
                [4 * p + q + sum(v[i] for v in C) for i in (0, 1)], [13, 13]
            )
            self.assertEqual(sum(c[2] for c in C), 2)
        self.assertEqual(
            Counter(min(a[0], b[0]) for t, a, b in z["controls"]), {3: 8, 4: 4}
        )
        self.assertEqual(z["cycles"][-2:], [[[3, 17], 28], [[3, 18], 4068]])
        a, b, c, d = map(mixed, np.eye(4, dtype=int))
        O = np.zeros_like(a)
        U = list(range(8)) + [9, 11]
        V = list(range(4)) + [4, 5] + list(range(8, 12))
        G = np.block([[c, d, O], [a, O, b], [O, O, d]])[U, :][:, V]
        J = np.array(z["trace"]["cycleInverse"])
        self.assertTrue(np.array_equal(G @ J % 2, np.eye(10)))
        for x, y in product(range(3), repeat=2):
            D = np.zeros((3, 3), dtype=int)
            D[x, y] = 1
            for k in (a, b, c, d):
                H = np.kron(D, k)[U, :][:, V]
                self.assertEqual(np.trace(H @ J) % 2, 0)

    def test_global_price(self):
        w = saved("weighted")
        self.assertEqual(w["price"]["visited"], 192)
        for gap, i, j, m, d, r, a, b, x, y in w["price"]["cases"]:
            self.assertEqual(gap, 110 * d - min(a, b))
            self.assertGreaterEqual(gap, 0)
        self.assertEqual(w["coincidence"], [1, 2, 3, 4, 5, 6, 7, 9, 10, 12, 13, 15, 18])
        for (n, s, a, b), c in w["losses"]:
            if not s:
                self.assertLessEqual(a + b, 3 * (n - 1))
        self.assertEqual(sum(c for (n, s, a, b), c in w["losses"] if n == 2), 256)

    def test_simultaneous_prices(self):
        w = saved("weighted")
        K = w["panels"]
        p = K["weights"]

        def cost(row):
            return sum(a * b for a, b in zip(p, row, strict=True))

        self.assertEqual(
            list(map(cost, K["short"])),
            [22, 22, 28, 22, 28, 26, 28, 22, 26, 28, 28, 28, 28, 28, 28],
        )
        self.assertEqual(cost(K["intact"]), 84)
        self.assertEqual([56 + cost(v) for v in K["leaf"]], [75] * 4)
        self.assertEqual(56 + cost(K["paired"]), 159)
        for n in (1, 2):
            h = {v: c for (m, t, v), c in K["cycles"] if m == n and not t}
            self.assertEqual(sum(h.values()), 16**n - 4)
            self.assertEqual(min(h), 78 * n)
        r = w["combined"]
        self.assertEqual(r["visited"], 192)
        self.assertEqual(
            {(u, v) for _, u, v, *_ in r["tight"]}, set(product(range(2), repeat=2))
        )
        for gap, i, j, m, d, k, a, b, x, y in r["cases"]:
            self.assertEqual(
                [a, b], [114 * k - 48 * (i + j - 2), 450 - 75 * (i + j - 2)]
            )
            self.assertEqual(gap, 48 * d - min(a, b))
            self.assertGreaterEqual(gap, 0)
        self.assertEqual(
            w["through"], [*range(1, 14), 15, 16, 18, 19, 21, 22, 24, 27, 30, 33]
        )

    def test_interactive_data(self):
        import re
        from pathlib import Path

        figures = Path(__file__).parent / "composition" / "campaign53_figures.html"
        html = figures.read_text()
        tag = '<script type="application/json" id="evidence">'
        d = json.loads(html.split(tag)[1].split("</script>")[0])
        self.assertEqual(d["six"], saved("tradeoff")["integral"]["six"])
        self.assertEqual(
            d["tails"],
            [
                {k: r[k] for k in ["k", "levels", "W"]}
                for r in saved("spaced")["examples"]
            ],
        )
        ids = re.findall(r' id="([^"]+)"', html)
        self.assertEqual(len(ids), len(set(ids)))
        for href in re.findall(r'href="([^"]+)"', html):
            if href.startswith("#"):
                self.assertIn(href[1:], ids)
            else:
                self.assertTrue((figures.parent / href.split("#")[0]).is_file())

    def test_pairing_labels_and_terms(self):
        import numpy as np
        import sympy as sp

        from composition.fiftythree._pairing import recover

        T = saved("tradeoff")
        D = T["pairing"]
        sig = D["signatures"]
        self.assertEqual(len(sig), 15)
        self.assertTrue(all(len(a) == 32 for a in sig))
        for i, j in combinations(range(1, 16), 2):
            self.assertEqual(sig[i - 1] == sig[j - 1], {i, j} <= {6, 9, 15})
        for row in D["labels"]:
            sides = [s for s in row if s.bit_count() == 2]
            self.assertEqual(len(sides), 2)
            self.assertTrue(all(s in (3, 5, 10, 12) for s in sides))
        for v, w in product(range(4), repeat=2):
            self.assertEqual(
                len(set(D["labels"][v]) & set(D["labels"][w])),
                [6, 2, 3][(v ^ w).bit_count()],
            )

        # Verify the full array over Z and the invariant graph with uncompressed vectors.
        short, inputs, outputs = map(
            np.array, zip(*D["connected"]["terms"], strict=True)
        )
        words = list(zip(short, inputs, outputs, strict=True))
        value = np.einsum("ni,nj,nk->ijk", short, inputs, outputs)
        true = np.zeros((4, 8, 8), dtype=int)
        for i, j, b in product(range(2), range(2), range(4)):
            if (i, j) != (0, 1) or b in (2, 3):
                true[2 * i + j, 4 * j + b, 4 * i + b] = 1
        self.assertTrue(np.array_equal(value, true))
        edges = []
        for j, i in combinations(range(12), 2):
            a = inputs[i].reshape(2, 4) @ outputs[j].reshape(2, 4).T
            b = inputs[j].reshape(2, 4) @ outputs[i].reshape(2, 4).T
            if (a % 2).any() or (b % 2).any():
                edges.append((i, j))
        self.assertEqual(sorted(edges), sorted(map(tuple, D["connected"]["edges"])))
        I = sp.eye(12)
        self.assertEqual(
            sp.Matrix.vstack(*(I[i, :] - I[j, :] for i, j in edges)).rank(), 11
        )
        X, Y = recover([1, 1], words)
        self.assertTrue(np.array_equal(X, np.eye(2)))
        self.assertTrue(np.array_equal(X, Y))
        # A basis change on the intact blocks and inverse change on the dual.
        outputs[:, 2] ^= outputs[:, 3]
        outputs[:, 6] ^= outputs[:, 7]
        inputs[:, 3] ^= inputs[:, 2]
        inputs[:, 7] ^= inputs[:, 6]
        X, Y = recover([1, 1], words)
        self.assertEqual(X.tolist(), [[1, 1], [0, 1]])
        self.assertEqual(Y.tolist(), X.tolist())
        with self.assertRaises(ValueError):
            recover([0, 1], words)
        for v in range(4):
            i, c = divmod(v, 2)
            for s in range(1, 16):
                for left, right in product(range(2), repeat=2):
                    if left and s != 1 << (v ^ 2):
                        continue
                    if right and s != 1 << (v ^ 1):
                        continue
                    # At a missing entry at least two of the three factors are even.
                    self.assertLessEqual(left + right + ((s >> (2 * i + c)) & 1), 1)
        self.assertEqual(
            [row[:2] for row in D["inverse"]], [[h, 4**h] for h in range(1, 5)]
        )
        self.assertEqual(
            D["small"],
            [
                [[0, 0], 729, 3, 726],
                [[0, 1], 9, 1, 8],
                [[0, 2], 9, 1, 8],
                [[0, 3], 27, 1, 26],
            ],
        )

    def test_equal_cost_integer_lifts(self):
        import numpy as np
        import sympy as sp

        from composition.fiftythree._pairing import integral_basis, lift

        D = saved("tradeoff")
        for h, n, classes, heights in D["pairing"]["inverse"]:
            self.assertEqual(sum(f for _, f in heights), n)
            self.assertEqual(sum(f for _, f in classes), n)
            self.assertLessEqual(max(v for v, _ in heights), (h * 2**h) ** 2)
        for n in range(1, 4):
            good = 0
            for z in product(range(2), repeat=n * n):
                a = np.array(z).reshape(n, n)
                try:
                    X, Y = integral_basis(a)
                except ValueError:
                    self.assertFalse(int(sp.Matrix(a).det()) % 2)
                else:
                    good += 1
                    self.assertEqual(abs(int(sp.Matrix(X).det())), 1)
                    self.assertTrue(np.array_equal(X @ Y, np.eye(n)))
                    self.assertTrue(np.array_equal(X % 2, a))
            self.assertEqual(good, (1, 6, 168)[n - 1])
        # Mix equal short factors across all four corners, then change the intact basis.
        F = [[], [], []]
        signed = D["integral"]["six"]
        for v in range(4):
            for s, b, w in signed:
                F[0].append([s[j ^ v ^ 1] for j in range(4)])
                for vec, shift, store in ((b, (v ^ 1) % 2, F[1]), (w, v // 2, F[2])):
                    a = np.zeros(16, dtype=int)
                    for j, k in product(range(2), repeat=2):
                        a[8 * (j ^ shift) + v + 4 * k] = vec[2 * j + k]
                    store.append(a)
        S, B, W = map(np.asarray, F)
        expected = np.einsum("ni,nj,nk->ijk", S, B, W)
        for j, k in combinations(range(24), 2):
            if np.array_equal(S[j] % 2, S[k] % 2):
                W[j] ^= W[k]
                B[k] ^= B[j]
        for j, k in [(0, 1), (3, 0), (2, 0), (1, 3)]:
            W[:, [4 + j, 12 + j]] ^= W[:, [4 + k, 12 + k]]
            B[:, [4 + k, 12 + k]] ^= B[:, [4 + j, 12 + j]]
        given = list(zip(S % 2, B % 2, W % 2, strict=True))[::-1]
        answer = lift(list(range(4)), given, signed)
        self.assertEqual(len(answer), 24)
        got = np.zeros_like(expected, dtype=object)
        for t, src in zip(answer, given, strict=True):
            for v, w in zip(t, src, strict=True):
                self.assertTrue(np.array_equal(v % 2, w))
            for i, a in enumerate(t[0]):
                got[i] += a * np.outer(t[1], t[2])
        self.assertTrue(np.array_equal(got, expected))

    def test_pairing_logarithm(self):
        from math import factorial
        from math import prod as multiply

        D = saved("tradeoff")["pairing"]
        g = [1]
        for n in range(1, 9):
            g.append(g[-1] * (1 << (n - 1)) * ((1 << n) - 1))
        x = {}
        connected = {}
        for d, groups, allterms, paired, grouporder, one in D["counts"]:
            self.assertEqual(groups, g[sum(d)])
            self.assertEqual(grouporder, multiply(g[i] for i in d))
            self.assertEqual(grouporder, paired * multiply(factorial(i) for i in d))
            nums = [
                sum(d[j] for j in range(4) if s in D["labels"][j]) for s in range(1, 16)
            ]
            self.assertEqual(allterms, multiply(g[i] // factorial(i) for i in nums))
            for z, m in product(range(2), range(4)):
                w = tuple(d[(((i & 1) * 2 + i // 2) if z else i) ^ m] for i in range(4))
                if w in connected:
                    self.assertEqual(connected[w], Q(one, grouporder))
                if w in x:
                    self.assertEqual(x[w], Q(allterms, grouporder))
                x[w] = Q(allterms, grouporder)
                connected[w] = Q(one, grouporder)
        self.assertEqual(len(x), comb(12, 4) - 1)
        # Direct truncated log(1+x) checks the recurrence using no Euler weights.
        L = Counter()
        power = {(0, 0, 0, 0): Q(1)}
        sizes = [[k for k in x if sum(k) <= n] for n in range(9)]
        for j in range(1, 9):
            nxt = Counter()
            for a, q in power.items():
                for b in sizes[8 - sum(a)]:
                    k = tuple(v + w for v, w in zip(a, b, strict=True))
                    nxt[k] += q * x[b]
            for k, v in nxt.items():
                L[k] += v * Q((-1) ** (j + 1), j)
            power = nxt
        self.assertEqual(dict(L), connected)

    def test_edit_rank_curve(self):
        import numpy as np

        from composition.fiftythree.tradeoff import bound, construction

        v = saved("tradeoff")["integral"]
        self.assertEqual(v["six"], saved("rigidboxes")["upper"][1])
        for m, table in enumerate(v["ranks"], 1):
            # Dynamic programming on singletons costing one per retained
            # entry and two-block constructions retaining seven or eight.
            dp = [[4 * m + 1] * (4 * m + 1) for _ in range(m + 1)]
            dp[0][0] = 0
            for i in range(1, m + 1):
                for size, cells, cost in [
                    *((1, j, j) for j in range(5)),
                    (2, 7, 6),
                    (2, 8, 7),
                ]:
                    if size > i:
                        continue
                    for j in range(cells, 4 * i + 1):
                        dp[i][j] = min(dp[i][j], dp[i - size][j - cells] + cost)
            self.assertEqual(dp[-1][::-1] + [0], table)
            for k, r in enumerate(table):
                self.assertEqual(r, bound(m, k))
                if 7 * r + 6 * k == 24 * m:
                    self.assertEqual((4 * m - k) % 7, 0)
                self.assertGreaterEqual(7 * r + 6 * k, 24 * m)
        self.assertEqual(
            [
                next(k for k, r in enumerate(v["ranks"][m - 1]) if r <= 2 * m)
                for m in (11, 14, 20)
            ],
            [19, 24, 34],
        )
        for m, k in [
            (1, 0),
            (2, 1),
            (3, 2),
            (5, 3),
            (6, 7),
            (11, 18),
            (11, 19),
            (14, 24),
            (21, 35),
            (22, 93),
        ]:
            triple = construction(m, k, v["six"])
            residual = np.zeros((4, 2 * m, 2 * m), dtype=int)
            for i, c, j in product(range(2), range(2), range(m)):
                residual[2 * i + c, j + c * m, j + i * m] = 1
            for a, b, c in triple:
                residual -= np.multiply.outer(np.multiply.outer(a, b), c)
            self.assertEqual(np.count_nonzero(residual), min(k, 4 * m))
            if 7 * len(triple) + 6 * k == 24 * m:
                drops = Counter(np.nonzero(residual)[1] % m)
                counts = Counter(drops[j] for j in range(m))
                self.assertEqual(counts[0], counts[1])
                self.assertTrue(set(counts) <= {0, 1, 4})
        with self.assertRaises(ValueError):
            bound(0, 0)

    def test_defect_prices(self):
        V = saved("tradeoff")["local"]
        self.assertEqual(len(V["charges"]), 416)

        # Recompute the minima by assigning each spare supply a code.
        def side(t, F):
            if t == 6:
                return 15
            best = 100
            for d in product(range(5), repeat=t - len(F)):
                n = Counter((*F, *d))
                r = 0
                w = 0
                for j in [0, 2]:
                    if not n[j] * n[j + 1]:
                        continue
                    r += 1
                    w += max(
                        [0]
                        + [
                            3 if n[a] == 1 else 2 if n[a] == 2 else 0
                            for a in (j, j + 1)
                            if a not in F
                        ]
                    )
                best = min(best, 3 * max(0, 2 * t - 2 * r - 3) + w)
            return best

        from functools import cache

        side = cache(side)
        for t, u, M, b, f in V["charges"]:
            G = tuple(i for i in range(4) if (M >> i) & 1)
            g = tuple(2 * (i % 2) + i // 2 for i in G)
            self.assertEqual(f, side(t, G) + side(u, g))
            self.assertEqual(b, max(0, t - 1, u - 1, t + u - 2 - len(G)))
            if (t, u, M) == (4, 4, 15):
                self.assertEqual(f, 6)
            elif f < 3 * b:
                j = (G if t == 3 else g)[0]
                self.assertIn([t, u, M, j ^ 1], V["double_supplies"])
                self.assertEqual(f, 5)
        self.assertEqual(len(V["double_supplies"]), 8)

    def test_observed_rank_prices(self):
        import numpy as np

        from composition.fiftythree.tradeoff import maps

        v = saved("tradeoff")

        def r(a):
            # Use high pivots, independent of the kernel helper.
            B = {}
            for z in np.packbits(a % 2, axis=1, bitorder="little"):
                x = int.from_bytes(z.tobytes(), "little")
                while x:
                    pivot = x.bit_length()
                    if pivot not in B:
                        B[pivot] = x
                        break
                    x ^= B[pivot]
            return len(B)

        for (W, P, Qcol), row in zip(maps(), v["observations"]["raw"], strict=True):
            for i, A in enumerate(W):
                # Compute each center price directly by bordering each of the
                # three ranks, dispensing with the descended observations.
                B, C = W[i ^ 1], W[i ^ 2]
                X, Y = np.eye(len(A), dtype=int), np.zeros_like(A)

                def border(U, V, A=A, B=B, C=C, Y=Y):
                    return r(np.block([[U @ A @ V, U @ B], [C @ V, Y]]))

                self.assertEqual(
                    row[16 + i],
                    border(P, X) + border(X, Qcol) - border(P, Qcol) - r(B) - r(C),
                )
            for s in range(1, 16):
                z = np.bitwise_xor.reduce([W[i] for i in range(4) if s >> i & 1])
                self.assertEqual(row[s - 1], r(P @ z) + r(z @ Qcol) - r(P @ z @ Qcol))

        def pair(D, X, Y):
            # Consecutive left equations uD=vX, vD=wY. Count the
            # dimension lost by imposing the extra equation vX=0.
            O = np.zeros_like(D)
            H = np.block([[D, O], [X, D], [O, Y]])
            return r(np.hstack([H, np.vstack([O, X, O])])) - r(H)

        for idx, c in zip((0, 1, 3), v["cycles"]["raw_pairs"], strict=True):
            W, P, Qcol = maps()[idx]
            G = np.block([[W[0], W[1]], [W[2], W[3]]])
            R = np.kron(np.eye(2, dtype=int), P)
            S = np.kron(np.eye(2, dtype=int), Qcol)
            directions = [
                np.kron(np.eye(4, dtype=int)[j].reshape(2, 2), z)
                for j in range(4)
                for z in W
            ]
            for i, j in product(range(16), repeat=2):
                U, V = directions[i], directions[j]
                value = pair(R @ G, R @ U, R @ V)
                if idx != 1:
                    value += pair((G @ S).T, (V @ S).T, (U @ S).T)
                self.assertEqual(c[i][j], value)
        a, b, d = map(np.asarray, v["cycles"]["raw_pairs"])
        X = 10 * a + 17 * b + 14 * d
        h = np.zeros_like(X)
        for i, j, invert in product(range(2), repeat=3):

            def turn(t, i=i, j=j, invert=invert):
                p, q = divmod(t, 2)
                if invert:
                    p, q = q, p
                return 2 * (p ^ i) + (q ^ j)

            w = [4 * turn(k // 4) + turn(k % 4) for k in range(16)]
            H = X[np.ix_(w, w)]
            h += H.T if invert else H
        self.assertEqual(h.tolist(), v["cycles"]["cycle_loss"])
        self.assertEqual(h.max(), 576)
        self.assertEqual(v["cycles"]["path_loss"], 444)
        C = h >= 264
        for n in (2, 3, 4):
            self.assertEqual(np.trace(np.linalg.matrix_power(C.astype(int), n)), 4)
        self.assertEqual(C.diagonal().sum(), 4)
        self.assertEqual(
            Counter(x[2] for x in v["cycles"]["short_cycles"]),
            {5020: 4, 7804: 4, 10588: 4},
        )
        for row, weights, limit in zip(
            ("main", "tie"), (v["weights"], v["second"]), (108, 20), strict=True
        ):
            t = np.asarray(weights) @ np.asarray(v["observations"]["sums"])
            self.assertEqual(t.tolist(), v["observations"][row])
            self.assertEqual(max(t[:15]), limit * 8)
        self.assertEqual(
            min(v["observations"]["main"][20 + i] for i in range(16) if i % 5), 289 * 8
        )

    def test_isolated_base(self):
        d = saved("spaced")
        a, b = d["interval"]
        self.assertEqual((a, b, len(d["words"])), (947, 6122, 5176))
        self.assertEqual(max(map(len, d["words"])), 55)
        # Compare actual affine endpoints for two different starting
        # representatives, without either transition or the backward search.
        for r, w in enumerate(d["words"], a):
            self.assertNotIn("00", w)
            q = Q(1)
            x = 0
            mod = 1
            for bit in map(int, reversed(w)):
                q = (2 * q + bit) / (3**bit)
                self.assertLess(q, 10)
                mod *= 2
                x = (2 * x - bit) * pow(3, -bit, mod) % mod
            self.assertLessEqual(100 * q, 111 + 119 * (Q(r + 1, 729) - 1))
            for u in (x + mod, x + 2 * mod):
                y = 729 * u + r
                gap = 6
                for bit in map(int, w):
                    self.assertEqual(u % 2, bit)
                    gap += y % 2 - bit
                    u = (3 * u + 1) // 2 if bit else u // 2
                    y = (3 * y + 1) // 2 if y % 2 else y // 2
                self.assertEqual((u, gap), (y, 0))
        self.assertTrue(all(Q(v) < Q(199, 200) for v in d["ratios"]))

        # Reconstruct the first six bits and then five more using actual
        # trajectories with a common large enough leading scale.
        def step(z):
            return (3 * z + 1) // 2 if z % 2 else z // 2

        cube = {2: Q(64, 3), 4: Q(1000, 9), 5: Q(1728, 9), 6: Q(1000, 3)}
        bound = []
        for delta, t, D in d["first"]:
            z = 64 * (2**11 - 1) - delta
            j = 0
            for _ in range(11):
                j += z % 2
                z = step(z)
            self.assertEqual((5 - j, 3**j * 64 - 1 - z), (t, D))
            if D:
                bound.append(Q(27) ** t * cube.get(D, (D + 1) ** 3))
        self.assertEqual(min(bound), Q(1000, 3))

    def test_isolated_suffixes(self):
        # Exhaust the short words against all reachable endpoint classes.
        # When weights differ only their common residue precision is fixed.
        for n in range(1, 11):
            by_weight = {}
            keep = []
            for w in product(range(2), repeat=n):
                s = sum(w)
                B = 0
                suffix = 0
                counts = []
                best = Q(1)
                for i in reversed(range(n)):
                    if w[i]:
                        B += 2**i * 3**suffix
                        suffix += 1
                    counts.append(suffix)
                    best = max(best, Q((B >> i) + 2 ** (n - i), 3**suffix))
                self.assertEqual(
                    2 * B,
                    3**s
                    - 2 ** (n - 1)
                    + sum(2 ** (n - i - 2) * 3**v for i, v in enumerate(counts[:-1])),
                )
                by_weight.setdefault(s, []).append((B, counts[:-1]))
                if best <= 10 and not any(x == y == 0 for x, y in pairwise(w)):
                    keep.append((s, B, counts[:-1]))
            for s, B, counts in keep:
                for t, L in by_weight.items():
                    M = 3 ** min(s, t)
                    for C, other in L:
                        if (B - C) % M == 0:
                            self.assertTrue(
                                all(x <= y for x, y in zip(other, counts, strict=True))
                            )
                            self.assertLessEqual(C - B, 3**s)

    def test_isolated_minima(self):
        def step(x):
            return (3 * x + 1) // 2 if x % 2 else x // 2

        def census(i, j, x):
            stack = [(i, j, x)]
            hits = []
            while stack:
                n, s, y = stack.pop()
                if not s:
                    hits.append(y << n)
                    continue
                if n > s:
                    stack.append((n - 1, s, 2 * y))
                if y % 3 == 2:
                    stack.append((n - 1, s - 1, (2 * y - 1) // 3))
            return min(hits), len(hits)

        full = []
        for case in saved("spaced")["examples"]:
            w = case["W"]
            K = case["k"]
            self.assertEqual(w[0], "0")
            self.assertNotIn("00", w)
            m = len(w)

            def price(w):
                q = Q(1)
                high = q
                for bit in reversed(w):
                    q = (2 * q + int(bit)) / 3 ** int(bit)
                    high = max(high, q)
                return q, high

            q, hi = price(w)
            self.assertEqual((q, hi), (Q(case["height"]), Q(case["peak"])))
            self.assertTrue(5 < q < 6 and hi < 10)
            # Reconstruct possible levels from the actual original pair.
            const = case["original"]
            x = int(const[1])
            for _ in range(const[0] - m):
                x = step(x)
            goal = x
            for bit in w:
                self.assertEqual(goal % 2, int(bit))
                goal = step(goal)
            matches = []
            t = x + 5
            for k in range(K + 1):
                y = t - 1
                j = 0
                for _ in range(m):
                    j += y % 2
                    y = step(y)
                if (y, j) == (goal, w.count("1") - k):
                    matches.append(k)
                t *= 3
            self.assertEqual(matches, case["levels"])
            l = matches[0]
            self.assertGreaterEqual(q - 5, Q(1, 3**l))
            for k, rec in [(l, case["minimum"]), (K, const)]:
                n, x, y, idx, lag, gap = rec
                self.assertEqual(int(x) - int(y), 17 + 64 * (2 ** (k - l) - 1))
                u, v = int(x), int(y)
                a = b = 0
                ratio = Q(1)
                event = None
                bits = []
                for i in range(n):
                    if v * ratio < u:
                        event = (i, a - b)
                    a += u % 2
                    b += v % 2
                    ratio *= Q(3 ** (u % 2), 3 ** (v % 2))
                    bits.append(str(u % 2))
                    u = step(u)
                    v = step(v)
                self.assertEqual((u, a), (v, b))
                self.assertEqual(event, (idx, lag))
                if k == l:
                    self.assertEqual(event, (6, 3))
                else:
                    self.assertIn(lag, (1, 2))
                self.assertEqual("".join(bits), "10100110010" + "110" * k + w)
                self.assertEqual(price(bits)[1], 70 + Q(gap))
                self.assertEqual(Q(gap), Q(1024, 81) * Q(8, 9) ** k * (q - 5))
                if K <= 13:
                    lo, c = census(n, a, u)
                    self.assertEqual(lo, int(y))
                    full.append(c)
        self.assertEqual(full, [15, 19, 17, 17, 20, 52, 20, 52])
