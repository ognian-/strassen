"""Use literal ordinary paths and the first label of each square ring."""

import json
from fractions import Fraction
from itertools import combinations, product
from math import isqrt
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.ringhistory import admissible, allrows, classes


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/ringhistory.json").read_text())


def measure(n, length, clock, c):
    z = [n]
    bits = ""
    for _ in range(length):
        bits += str(n % 2)
        if n % 2:
            n = 3 * n + 1
            if clock:
                z.append(n)
        n //= 2
        z.append(n)
    return bits, [(1 + isqrt(a - c)) // 2 % 4 for a in z[: length + 1]]


class Rings(TestCase):
    def test_confirm(self):
        for cohort in data()["groups"]:
            for name, (keys, key, ns) in cohort["starts"].items():
                peak = name == "peak"
                w = cohort["census"][-1][-1] if peak else cohort["failed"][name][0]
                seen = []
                for n in ns:
                    bits, z = measure(n, len(w), cohort["ordinary"], cohort["c"])
                    self.assertEqual(w, bits)
                    self.assertEqual(key, [z[k] for k in keys])
                    seen.append(z)
                self.assertEqual(len(seen), len(set(map(tuple, seen))))
                if peak:
                    self.assertEqual(len(seen), cohort["census"][-1][-2])
                else:
                    x, known = cohort["failed"][name][-2:]
                    self.assertEqual(seen, known)
                    self.assertNotIn(x, seen)
                    for subset in combinations(range(len(x)), int(name)):
                        self.assertTrue(
                            any(all(r[i] == x[i] for i in subset) for r in seen)
                        )

    def test_exception(self):
        _, cells, _, small = allrows((0,) * 4, True, 2, 4)
        self.assertNotIn((3, 2, 1, 1, 0), cells)
        self.assertEqual(small, {(3, 2, 1, 1, 0): 32})
        self.assertEqual(measure(32, 4, True, 2)[1], [3, 2, 1, 1, 0])

    def test_mod2(self):
        for w in product((0, 1), repeat=6):
            for clock in (True, False):
                self.assertEqual(len(admissible(classes(w, clock), 2)), 128)

    def test_pressure(self):
        for C, clock, values in data()["complete"]:
            masses = [Fraction(0)] * 10
            for k in range(10):
                for w in product((0, 1), repeat=k):
                    i = k + clock * sum(w)
                    if i >= 10:
                        continue
                    y = Fraction(1)
                    for b in reversed(w):
                        y = (2 * y + b) / (1 + 2 * b)
                        if y > C:
                            break
                    else:
                        masses[i] += Fraction(9 ** sum(w), 4**k)
            self.assertEqual(masses, list(map(Fraction, values[:10])))
