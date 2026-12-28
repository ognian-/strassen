"""Direct compositions, adversarial origins and the state count."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from unittest import TestCase

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/sixthjet.json").read_text()
)


def compose(words, C=2, K=1, B=5):
    q = [0, 1, 0, 0, 0, 0, 0]
    for p in words:
        a = Q(2) ** p
        local = [0, a, 0, C - K * a, B, a * a, 1]
        power = q
        vals = [0] * 7
        for degree in range(1, 7):
            vals = [x + y * local[degree] for x, y in zip(vals, power)]
            power = [sum(q[j] * power[k - j] for j in range(1, k)) for k in range(7)]
        q = vals
    return q


class TestJet(TestCase):
    def test_sixth(self):
        tables = []
        for w in R["fixed"][0]["words"]:
            bits = [
                (1 if j == "E" else -1 if j == "D" else 0) * (-1 if i % 3 == 0 else 1)
                for i, j in enumerate(w)
            ]
            tables.append([compose(bits[i:] + bits[:i]) for i in range(len(bits))])
        left, right = tables
        rows = R["wave"][0][1][1]["sixth"]
        self.assertEqual(len(rows), 46)
        for i, j, P, T in rows:
            a, b = left[i - 24], right[j - 24]
            self.assertEqual(a[:6], b[:6])
            self.assertEqual(a[6] - b[6], 5 * (2 * Q(P) - Q(T)))

    def test_fibonacci(self):
        f, g = 1, 1
        for n in range(1, 9):
            c = Counter()
            form = set()
            for word in product((-1, 0, 1), repeat=n):
                x = y = 0
                A = 1
                for d in word:
                    x, y = x + A * d, y + 2 * A * d * x + 5 * A * A
                    A *= 2
                c[x] += 1
                form.add((x, y))
            self.assertEqual(len(form), 3**n)
            self.assertEqual(max(c.values()), g)
            f, g = g, f + g

    def test_two_origins(self):
        for w, streams, groups, joint in R["examples"]:
            for clock, p, group in zip(((1, -1), (1, 1, -1)), streams, groups):
                for v in group:
                    self.assertEqual(Counter(v), Counter(w))
                    self.assertIn(
                        p,
                        [
                            [
                                clock[(j + k) % len(clock)]
                                * ("END".index(v[j % len(v)]) - 1)
                                * (-1)
                                for j in range(len(p))
                            ]
                            for k in range(len(clock))
                        ],
                    )
            self.assertEqual(set(joint), set(groups[0]) & set(groups[1]))
