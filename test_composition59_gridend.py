"""Verify the two-origin charts and the return to actual unmarked addresses."""

import json
from collections import Counter
from fractions import Fraction
from itertools import product
from unittest import TestCase

from sympy import Poly, sympify

from composition.campaign59 import ARCHIVE
from composition.fiftynine import _stars as s


def data(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class TestGrids(TestCase):
    def test_poles(self):
        raw = data("twomarks")
        runs = raw["runs"]
        self.assertEqual(
            Counter(tuple(r["pairs"][1]) for r in runs),
            {(4, 8): 14, (3, 4): 6, (4, 7): 2},
        )
        self.assertEqual(sum(r["checks"] for r in runs), 5939)
        self.assertEqual(sum(len(r["special"]) for r in runs), 149)
        self.assertEqual(max(r["degree"] for r in runs), 15)
        all_counts = Counter()
        for r in runs:
            a, b, c, d = r["arrow"]
            self.assertEqual(abs(a * d - b * c), 1)
            all_counts.update(dict(r["generic"]))
            for p, v in r["special"]:
                all_counts.update(dict(v))
                self.assertEqual(str(Fraction(p)), p)
        self.assertEqual(all_counts, raw["counts"])
        self.assertEqual(
            all_counts,
            {"3": 1490, "4": 144, "joint": 1710, "triple_rows": 352, "conics": 216},
        )
        # The first branch is genuinely larger at a pole.
        t = runs[0]
        self.assertEqual(dict(t["generic"])["3"], 9)
        for v in [Fraction(-2), Fraction(-1, 2), Fraction(2027, 2028)]:
            h, examples = s.trial(*map(tuple, t["pairs"]), tuple(t["arrow"]), v, bool)
            self.assertFalse(examples)
            self.assertEqual(
                {str(k): u for k, u in h.items()},
                dict(dict(t["special"]).get(str(v), t["generic"])),
            )
        self.assertEqual(dict(dict(t["special"])["-2"])["3"], 12)
        coeff = [-4, 9, -3, 15, -42] + [0] * 9 + [1, 2]
        self.assertEqual(
            s.coefficients(sum(e * s.S**j for j, e in enumerate(coeff))), coeff
        )

    def test_cover(self):
        old = data("cellpath")["remaining"]
        proj = data("projective")
        self.assertEqual(proj["by_dimension"], [[-1, 3931], [0, 179], [1, 16]])
        answers = data("gridend")
        finite = {i: (name, p) for i, name, p in answers["finite"]}
        lines = {i for i, *_ in answers["curves"]}
        seen = []
        counts = Counter()
        for i, num, dim, stage, g, ids in proj["records"]:
            for addr, n, k in ids:
                self.assertEqual([n, k], old[addr][:2])
                seen.append(addr)
            if dim < 0:
                self.assertEqual(g, "1")
                name = "unit"
            elif dim == 0:
                name, cert = finite[i]
                p = Poly(sympify(cert))
                self.assertIn(
                    p.as_expr(), [sympify(x.replace("^", "**")) for x in g.split(",")]
                )
                if name == "definite":
                    self.assertTrue(all(v % 2 == 0 for m in p.monoms() for v in m))
                    self.assertEqual(len({bool(a > 0) for a in p.coeffs()}), 1)
                else:
                    self.assertEqual(name, "golden")
                    self.assertEqual(p.degree(), 2)
                    self.assertEqual(p.discriminant(), 5)
            else:
                self.assertIn(i, lines)
                name = "curve"
            counts[name] += len(ids)
        self.assertEqual(sorted(seen), list(range(5232)))
        self.assertEqual(
            counts, {"unit": 4858, "definite": 336, "golden": 16, "curve": 22}
        )

    def test_physical_readings(self):
        tests = [test for *_, T in data("gridend")["curves"] for test in T]
        self.assertEqual(Counter(k for _, k, *_ in tests), {8: 8, 12: 12, 16: 2})
        old = data("cellpath")["remaining"]
        roots = {}
        visits = dead = no_real = 0
        for idx, k, (_t, w, Z, value, complement), generic, trials, nr in tests:
            self.assertEqual(
                [sorted(divmod(x, 16)) for x in w],
                [list(divmod(x, 16)) for x in old[idx][2:]],
            )
            self.assertNotEqual(value, 0)
            for i, j in product(range(4), range(4, 8)):
                a, b = divmod(w[i], 16)
                c, d = divmod(w[j], 16)

                def cell(u, v):
                    return (-1) ** ((u & v).bit_count() % 2)

                for turn in (False, True):
                    p, q = Z[i]
                    x, y = Z[j]
                    if turn:
                        p, q, x, y = q, -p, y, -x
                    got = (
                        p * x * cell(a, c)
                        + p * y * cell(a, d)
                        + q * x * cell(b, c)
                        + q * y * cell(b, d)
                    )
                    self.assertEqual(got, complement[i][j - 4] if turn else value)
            self.assertEqual(generic, [[], []])
            for f, m, result in trials:
                if f not in roots:
                    roots[f] = int(Poly(sympify(f)).count_roots())
                self.assertEqual(m, roots[f])
                self.assertGreater(m, 0)
                self.assertIn(result, ["forbidden", [[], []]])
                dead += int(result == "forbidden")
                visits += m
            no_real += nr
        self.assertEqual((no_real, dead, visits), (331, 62, 838))
        self.assertEqual(sum(len(x[-2]) for x in tests), 663)
