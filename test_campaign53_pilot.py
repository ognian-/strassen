"""Independent checks for the LIII Jones assessment."""

import json
import unittest
from importlib.util import find_spec
from itertools import product
from pathlib import Path
from string import ascii_lowercase as letters

from composition import campaign53_pilot as pilot
from composition import residuals
from composition.frontier import ROOT, check_disclosure, identifiers

EVIDENCE = Path(__file__).parent / "artifacts" / "campaign53_jones.json"


class JonesAssessment(unittest.TestCase):
    def test_record(self):
        expected = json.loads(EVIDENCE.read_text())
        self.assertEqual(json.loads(json.dumps(pilot.run())), expected)
        self.assertEqual(expected["controls"]["small_edits"]["corners_checked"], 16384)
        self.assertEqual(
            expected["controls"]["formal_edits"]["corners_checked_without_r"], 1024
        )
        self.assertLessEqual(
            identifiers(ROOT / "campaign52_plan.md"),
            identifiers(ROOT / "campaign53_plan.md"),
        )
        check_disclosure(ROOT / "campaign53_jones.md")

    def test_all_displayed_points(self):
        # For the root branch substitute the exact square in the sole o-dependent row.
        row = dict(zip(letters, residuals.almost(True)))
        for j, u, o in product(range(32), (0, 1), (None, 0, 2111, 2112)):
            point = row | {"c": j, "u": u, "o": o or 0}
            q = list(residuals.constraints(tuple(point[k] for k in letters)))
            if o is None:
                q[4] -= 4456449
            expected = [0] * 14
            expected[4] = 0 if o is None else 4456449 - o**2
            expected[6] = 1 - u
            expected[10] = -u * j * (j + 2)
            self.assertEqual(q, expected)

    def test_shortest_mask_separator(self):
        row = dict(zip(letters, residuals.almost(True)))

        # c=1 and 2 have the same active faces and no one-step mask separator.
        def next_masks(c):
            state = row | {"c": c, "u": 0}
            out = {}
            for k, s in product(letters.replace("k", ""), (-1, 1)):
                if state[k] + s >= 0:
                    out[k, s] = pilot.failures(
                        pilot.readings(state | {k: state[k] + s})
                    )
            return out

        self.assertEqual(next_masks(1), next_masks(2))
        self.assertEqual(
            [
                pilot.failures(pilot.readings(row | {"c": j - 1, "u": 1}))
                for j in (1, 2)
            ],
            [[5], [5, 11]],
        )

    @unittest.skipUnless(
        find_spec("sympy"), "optional independent symbolic verification"
    )
    def test_degree_and_incidence(self):
        from composition import jones_degree

        jones_degree.check_obstructions()
        for count, degree in (
            (25, 12),
            (26, 8),
            (27, 6),
            (28, 5),
            (30, 4),
            (32, 3),
            (41, 2),
        ):
            self.assertEqual(
                jones_degree.verify(degree), (count, count - 11, degree, 2 * degree)
            )
        for slope in (0, 1, 17):
            jones_degree.check_incidence(slope)
        with self.assertRaises(ValueError):
            jones_degree.lift(8, -1)

    @unittest.skipUnless(
        find_spec("sympy"), "optional independent symbolic verification"
    )
    def test_symbolic_certificates(self):
        import sympy as sp

        x = dict(zip(letters, sp.symbols(" ".join(letters))))
        F = sp.Matrix(residuals.constraints(tuple(x.values())))
        a, c, d, o, r, u = (x[k] for k in "acdoru")
        row = dict(zip(letters, residuals.almost(True)))

        def minor(cols, env):
            jac = F.jacobian([x[k] for k in cols])
            return jac.xreplace({x[k]: v for k, v in env.items()}).det(
                method="domain-ge"
            )

        self.assertEqual(minor("aefhjlmnopquvx", row | {"o": o}), 163200 * o)
        # Keep all large coordinates formal. Nonvanishing uses the XXII inequalities.
        base = row | {
            "a": a,
            "c": c,
            "d": d,
            "m": a,
            "o": o,
            "r": r,
            "s": 1,
            "u": u,
            "v": 2 * a - 3,
            "x": 2 * a**2 - 1,
            "y": 2 * a,
        }
        D = minor("hjfeoxrvmlcnsp", base)
        pivots = [
            -1,
            -1,
            -2 * a,
            -6,
            -1,
            -34,
            -1,
            -2 * o,
            -2 * base["x"],
            32 * r * base["y"] ** 4 * (a**2 - 1),
            1,
            -2 * u * (base["x"] + c * u),
            8 * a - 17,
        ]
        self.assertEqual(sp.expand(D - sp.prod(pivots)), 0)
        env = row | {"c": c, "o": o, "u": u}
        q = F.xreplace({x[k]: v for k, v in env.items()})
        energy = q.dot(q)
        self.assertEqual(q[10].diff(u).subs(u, 0), -2 * c)
        self.assertEqual(energy.diff(u).subs(u, 0), 0)
        self.assertEqual(energy.diff(u, 2).subs(u, 0).expand(), 8 * c**2 - 4)
        self.assertEqual(q[10].subs(u, 1).expand(), -(c**2) - 2 * c)
