"""Independent checks for the LIII assessment of the three Collatz models."""

import json
import unittest
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as Q
from importlib.util import find_spec
from itertools import product
from math import factorial
from pathlib import Path

from composition import collatz_fractal as cf
from composition import collatz_guard_dimension as guard
from composition import collatz_portraits as portraits
from composition.campaign51_pilot import path

ARCHIVE = Path(__file__).parent / "artifacts"
SAVED = json.loads((ARCHIVE / "campaign53_fractal.json").read_text())
PORTRAITS = json.loads((ARCHIVE / "campaign53_portraits.json").read_text())


class ContinuousCollatz(unittest.TestCase):
    def test_control_files(self):
        for name, value in (
            ("parity", cf.parity_panel()),
            ("history", cf.replay()),
            ("piecewise", cf.subdivision()),
            ("analytic", cf.traps()),
        ):
            self.assertEqual(json.loads(json.dumps(value)), SAVED[name])

    def test_words_and_guard(self):
        for x in range(512):
            trace = list(path(x, 9))
            self.assertEqual(trace, cf.walk(x, 9))
            bits = cf.word(trace)
            q = peak = Q(1)
            for i in reversed(range(len(bits))):
                q = (2 * q + bits[i]) / 3 ** bits[i]
                peak = max(q, peak)
                w = bits[i:]
                self.assertEqual(q, Q(2 ** len(w) + cf.offset(w), 3 ** sum(w)))
            self.assertEqual(cf.peak(bits), peak)
        self.assertEqual(cf.peak((0,) * 7), 128)
        self.assertEqual(cf.peak((1,) * 256), 1)

    def test_joint_precision(self):
        for k in range(2, 9):
            words = list(product((0, 1), repeat=k))
            for m in (1, 2, 3):
                rows = [(sum(w), cf.offset(w), cf.jet(w, m)) for w in words]
                for front in range(k):
                    for back in range(m * k + 1):
                        tags = {
                            (s, b % (1 << front), v % (1 << back)) for s, b, v in rows
                        }
                        self.assertEqual(
                            len(tags) == 2**k, front + (back + m - 1) // m >= k - 1
                        )

    def test_signed_chains(self):
        # A separate integer transition count, with no rational subdivisions.
        states = Counter({(j, 1, False): 1 for j in range(16)})
        for ref in SAVED["piecewise"]["refinements"]:
            edges = Counter()
            for (j, orientation, outside), multiplicity in states.items():
                lo, hi = cf.step(j), cf.step(j + 1)
                sign = orientation * (1 if hi > lo else -1)
                for k in range(min(lo, hi), max(lo, hi)):
                    edges[k, sign, outside or k >= 16] += multiplicity
            self.assertEqual(sum(edges.values()), ref["segments"])
            self.assertEqual(
                sum(t for (_, s, _), t in edges.items() if s == 1), ref["increasing"]
            )
            self.assertEqual(
                sum(t for (i, _, o), t in edges.items() if o and i < 16),
                ref["returned_now"],
            )
            states = edges
        for m in range(2, 201):
            for i in range(2 * m, 3 * m):
                lo, hi = sorted([cf.step(i), cf.step(i + 1)])
                self.assertLess(lo, 2 * m)
                self.assertGreater(hi, 3 * m)
        for x in range(4, 7):
            self.assertFalse(4 <= cf.step(x) <= 6)

    def test_rounded_inclusions(self):
        for scale in (1, 2, 5, 11):
            for bits in product((0, 1), repeat=10):
                inside = []
                for up in (True, False):
                    v = 0
                    highest = 0
                    for bit in reversed(bits):
                        v = (2 * v + 2 * up) // 3 if bit else 2 * v + scale
                        highest = max(highest, v)
                    inside.append(highest <= 69 * scale)
                legal = cf.peak(bits) <= 70
                self.assertTrue(inside[0] <= legal <= inside[1])
        for r in (Q(1), Q(17, 10), Q(2), Q(5), Q(6)):
            lo, hi = guard.log_interval(r, 10)
            value = (D(r.numerator) / r.denominator).ln()
            self.assertTrue(
                D(lo.numerator) / lo.denominator
                <= value
                <= D(hi.numerator) / hi.denominator
            )

    @unittest.skipUnless(find_spec("numpy"), "NumPy required for large guard vectors")
    def test_full_dimension_rows(self):
        second = json.loads((ARCHIVE / "campaign53_decision.json").read_text())
        for saved in (SAVED, second):
            self.check_dimension_rows(saved["guard_dimension"])

    def check_dimension_rows(self, data):
        limit = data["guard"]
        size = data["subdivisions"]
        for key in ["binary", "linear"]:
            entry = data[key]
            f, g = entry["weights"]
            for name in ("lower", "upper"):
                row = entry[name]
                up = name == "lower"
                vec = guard.vector(limit, size, up, (f, g), data["rounds"])
                self.assertEqual(len(vec) - 1, data["states"])
                self.assertTrue(all(x > 0 for x in vec[:-1]))
                rat = Q(row["ratio"])
                # Cross-multiply each row against the archived ratio, rebuilding
                # transitions from q = numerator/scale in the original coordinates.
                sign = 1 if up else -1
                minimum = None
                for i, z in enumerate(vec[:-1]):
                    numerator = size + i
                    even = 2 * numerator
                    odd = (
                        -(-(2 * numerator + size) // 3)
                        if up
                        else (2 * numerator + size) // 3
                    )
                    total = g * vec[odd - size] + (
                        f * vec[even - size] if even <= limit * size else 0
                    )
                    diff = sign * (rat.denominator * total - rat.numerator * z)
                    if i == row["index"]:
                        self.assertEqual(diff, 0)
                    minimum = diff if minimum is None else min(minimum, diff)
                self.assertEqual(minimum, 0)
                for w, b in zip(entry["weights"], entry["bases"], strict=True):
                    rate = (D(rat.numerator) / (rat.denominator * w)).ln() / D(b).ln()
                    self.assertGreater(sign * (rate - D(row["bound"])), 0)

    @unittest.skipUnless(find_spec("mpmath"), "mpmath required for higher precision")
    def test_analytic_jets(self):
        import mpmath as mp

        with mp.workdps(72):
            for name, value in zip(
                portraits.MAPS, (Q(3, 4), Q(-5, 4), Q(3, 4), Q(3, 4)), strict=True
            ):

                def fn(x, name=name):
                    return portraits.image(x, name, mp)

                for x in range(15):
                    self.assertLess(abs(fn(mp.mpf(x)) - cf.step(x)), mp.mpf("1e-66"))
                self.assertLess(
                    abs(
                        mp.diff(fn, 1) * mp.diff(fn, 2)
                        - mp.mpf(value.numerator) / value.denominator
                    ),
                    mp.mpf("1e-65"),
                )
                if name in ("G0", "G2"):
                    self.assertLess(
                        abs(mp.diff(fn, mp.mpf("0.5")) - int(name[-1])), mp.mpf("1e-65")
                    )
            for m in (1, 2, 3):
                for start in (1, 2, 6, 17):
                    bits = cf.word(cf.walk(start, 4))

                    def diff(z, bits=bits, m=m):
                        a = b = z
                        for _ in bits:
                            a = portraits.image(a, "F", mp)
                            b = portraits.image(b, "F", mp) + mp.mpf("1.5") * mp.sin(
                                mp.pi * b / 2
                            ) ** 2 * (mp.sin(mp.pi * b) / (-mp.pi)) ** (
                                m + 1
                            ) / factorial(m + 1)
                        return b - a

                    observed = (
                        mp.diff(diff, start, m + 1) * 2 ** (3 * m + 4) / 3 ** sum(bits)
                    )
                    self.assertLess(abs(observed - cf.jet(bits, m)), mp.mpf("1e-55"))

    def test_portrait_counts(self):
        checks = 0
        for row in PORTRAITS["rows"]:
            self.assertEqual(row["matched_coarse"], 121 * 61)
            self.assertFalse(row["mismatch"])
            for table, count in (("coarse_counts", 121 * 61), ("counts", 241 * 121)):
                for entry in row[table]:
                    self.assertEqual(sum(entry.values()), count)
            checks += row["rechecked"]
        self.assertEqual(checks, 295)
