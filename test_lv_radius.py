"""Independent integer replays for the spiral address pilot."""

import json
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from unittest import TestCase

from composition.liv_pilot.shells import point
from composition.lv_pilot import radius as pilot

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign55_pilot/radius.json").read_text()
)


def short(n):
    return (3 * n + 1) // 2 if n % 2 else n // 2


def peak(bits):
    q = Fraction(1)
    high = q
    for bit in reversed(bits):
        q = (2 * q + bit) / 3**bit
        high = max(q, high)
    return high


def minimum_cap(n, k):
    # For each suffix T**l(x) = (3**s*x + B)/2**l. Recover the
    # height at its left end from its two endpoint values, without B.
    values = [n]
    for _ in range(k):
        values.append(short(values[-1]))
    q = 1
    cap = 1
    for d, x in enumerate(reversed(values[:-1]), 1):
        q *= 3 if x % 2 else 1
        cap = max(cap, ((values[-1] + 1) * (1 << d) + q - 1) // q - x)
    return cap


class Radius(TestCase):
    def test_chart_and_corners(self):
        for centre in (1, 2):
            for r in range(1, 40):
                for a in range(4):
                    for t in range(1 - r, r + 1):
                        n = pilot.label(a, r, t, centre)
                        self.assertEqual(pilot.chart(n, centre), (a, r, t))
                        self.assertEqual(
                            point(n - centre + 1),
                            [(r, t), (-t, r), (-r, -t), (t, -r)][a],
                        )
        with self.assertRaises(ValueError):
            pilot.chart(1, 2)

    def test_traces_from_endpoints(self):
        for row in DATA["traces"]:
            k = row["bits"]
            for rec in row["records"]:
                r = rec["ring"]
                n = rec["centre"] + (2 * r - 1) ** 2
                for counts in rec["sides"]:
                    caps = [minimum_cap(x, k) for x in range(n, n + 2 * r)]
                    self.assertEqual(
                        [sum(h <= c for h in caps) for c in (70, 94)], counts
                    )
                    n += 2 * r

    def test_clocks(self):
        for n in range(1, 2049):
            b = pilot.word(n, 9)
            chain = [n]
            for i in b:
                self.assertEqual(i, chain[-1] % 2)
                if i:
                    chain.append(3 * chain[-1] + 1)
                chain.append(chain[-1] // 2)
            for x, (e, s, B) in zip(chain, pilot.forms(b, True), strict=True):
                self.assertEqual((1 << e) * x, 3**s * n + B)
        for bits in product((0, 1), repeat=8):
            self.assertEqual(peak(bits), peak(bits + (1,) * 4))
            self.assertEqual(peak(bits) <= 2, bits.count(0) <= 1)
            for c in (10, 70, 94):
                if peak(bits) <= c:
                    self.assertLessEqual(peak((1, 0, 1, 1) + bits), c)

    def test_clock_prefix_classes(self):
        for flag, cap, rows in DATA["classes"]["prefixes_by_classes"]:
            actual = Counter()
            for b in product((0, 1), repeat=10):
                if peak(b) > cap:
                    continue
                classes = {(0, 0)}
                i = j = t = 0
                for z in b:
                    if t >= 10:
                        break
                    j ^= z
                    if flag and z:
                        classes.add((i, j))
                        t += 1
                        if t == 10:
                            break
                    i ^= 1
                    classes.add((i, j))
                    t += 1
                actual[len(classes)] += 1
            self.assertEqual(dict(rows), actual)

    def test_three_dates(self):
        squares = [(2 * j + 1) ** 2 for j in range(2049)]
        for trial in DATA["coverage"]:
            ordinary = trial["ordinary"]
            joint = set()
            gap = Counter()
            for n in range(trial["residue_mod_16"], DATA["limit"] + 1, 16):
                u = n
                rs = []
                for _ in range(4):
                    rs.append(bisect_left(squares, u))
                    u = 3 * u + 1 if ordinary and u % 2 else short(u)
                if trial["two_odd_shortcuts_gap"]:
                    gap[2 * rs[2] - 3 * rs[0]] += 1
                joint.add((n // 16 % 8, *(r % 8 for r in rs)))
            self.assertEqual(gap, dict(trial["two_odd_shortcuts_gap"]))
            for q, a, b, _ in trial["modulus_radial_joint_first_full"]:
                low = {tuple(z % q for z in w) for w in joint}
                self.assertEqual(len(low), b)
                self.assertEqual(len({w[1:] for w in low}), a)

    def test_fixed_middle(self):
        self.assertEqual(short(12), 6)
        self.assertEqual(short(102), 51)
        self.assertEqual(tuple(x % 4 for x in pilot.chart(102)), pilot.chart(6))
        self.assertEqual(pilot.radius(51) % 4, 0)
        for case in DATA["seams"]:
            q = 1 << case["bits"]
            y = case["middle"]
            self.assertEqual(tuple(z % q for z in pilot.chart(y)), pilot.chart(6))
            self.assertEqual(pilot.radius(short(y)) % 4, 0)
            first, second = case["source_pair"]
            self.assertEqual(first % q, second % q)
            self.assertEqual(
                tuple(z % q for z in pilot.chart(first)),
                tuple(z % q for z in pilot.chart(second)),
            )
            actual = [pilot.radius(short(short(n))) for n in (first, second)]
            self.assertEqual(actual, case["final_radii"])
            self.assertEqual(actual[1] - actual[0], q // 2)
