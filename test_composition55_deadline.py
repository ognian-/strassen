"""Independent potential and ordinary-clock checks for the two height thresholds."""

import json
from fractions import Fraction as Q
from itertools import pairwise, product
from pathlib import Path
from unittest import TestCase

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign55/deadline.json").read_text()
)


def expand(table):
    p = [0] * table["size"][0]
    changes = dict(table["changes"])
    for j in range(len(p)):
        p[j] = changes.get(j, p[j - 1])
    return p


def follow(n, m):
    ordinary = odd = 0
    q = []
    for _ in range(m):
        q.append(n % 2)
        if n % 2:
            n = 3 * n + 1
            ordinary += 1
            odd += 1
        n //= 2
        ordinary += 1
    return n, odd, ordinary, q


def height(bits):
    q = top = Q(1)
    for b in reversed(bits):
        q = (2 * q + b) / 3**b
        top = max(q, top)
    return top


class Fees(TestCase):
    def test_graph(self):
        cost = expand(DATA["cost"])
        slope = expand(DATA["contraction"])
        it = iter(cost)
        states = {}
        for k in range(16):
            p = 3**k - 1
            D = (p & -p).bit_length() - 1
            states[k] = [
                dict(zip(range(3, 545), [next(it) for i in range(542)], strict=True))
                for _ in range(D + 2)
            ]
        self.assertIsNone(next(it, None))
        count = 0
        for k, tables in states.items():
            D = len(tables) - 2
            for v, P in enumerate(tables):
                for i, y in P.items():
                    one = range(3 * i // 2, min(544, 3 * (i + 1) // 2) + 1)
                    both = range(3 * (i - 100) // 4, 3 * (i - 99) // 4 + 1)
                    cases = []
                    if k == 0:
                        if i < 105:
                            cases.append((one, 0))
                        if i < 363:
                            cases.append((one, -1))
                        if 105 <= i < 158:
                            cases.append((range(3, 357), -1))
                        if i >= 158:
                            cases.extend([(both, 0), (both, -1)])
                        if i >= 363:
                            cases.append((both, 1))
                    elif v == 0:
                        cases = [(one, -1)] if i < 363 else [(both, 1), (both, 0)]
                    elif i < 105 or i < 158 and v > D:
                        cases = [(one, 0)]
                    else:
                        cases = [(both, -int(v == 1))]
                    for J, d in cases:
                        T = states[(k + d) % 16]
                        if v and not d:
                            amount = v - (J is not one)
                            if amount == D:
                                ids = range(D - int(v > D), D + 2)
                            else:
                                ids = (min(D, amount) - 1,)
                        else:
                            ids = range(len(T))
                        fee = (2 if J is one else 3) + 25 * d
                        self.assertGreaterEqual(
                            y, max(T[j][z] for j in ids for z in J) + fee
                        )
                        count += len(J) * len(ids)
                    if i < 363:
                        self.assertGreaterEqual(
                            slope[i], max(slope[j] for j in one) - 4649
                        )
                    if i >= 105:
                        self.assertGreaterEqual(
                            slope[i], max(slope[j] for j in both) + 5951
                        )
        self.assertEqual(DATA["cost"]["size"], [len(cost), count, 62])
        self.assertEqual(max(slope), 20457)

    def test_paired_entrances(self):
        for _, k, n, m, x, y, E in DATA["positive"]:
            X = follow(int(x), n)
            Y = follow(int(y), n)
            self.assertEqual(X[:3], Y[:3])
            self.assertEqual(X[2], m)
            self.assertEqual(int(x) - int(y), 2**k - 5)
            self.assertEqual(height(X[-1]), 10 + Q(E))
            self.assertNotIn([0, 0], [X[3][i : i + 2] for i in range(n - 1)])

    def test_literal_minima(self):
        for rec in DATA["scales"]:
            m, x, y, i, lag, gap = rec["meeting"]
            left = follow(int(x), m)
            right = follow(int(y), m)
            self.assertEqual(left[:3], right[:3])
            self.assertEqual(left[2], rec["ordinary"])
            self.assertEqual((i, lag), (6, 3))
            self.assertEqual(height(left[-1]), 70 + Q(gap))
            if rec["seed"] <= 64:
                w = rec["word"]
                X = 0
                for bit in w[::-1]:
                    X = (
                        2 * X
                        if bit == "0"
                        else (2 * X - 1) * pow(3, -1, 1 << len(w)) % (1 << len(w))
                    )
                X %= 1 << len(w)
                z, s = follow(X, len(w))[:2]
                all_levels = []
                for j in range(s + 1):
                    a, b = follow(3**j * (X + 5) - 1, len(w))[:2]
                    if (a, b + j) == (z, s):
                        all_levels.append(j)
                self.assertEqual(all_levels, rec["levels"])

    def test_zero_counter(self):
        for w in product((0, 1), repeat=12):
            if any(not a and not b for a, b in pairwise(w)) or height(w) > 11:
                continue
            self.assertGreaterEqual(sum(w), 2 * w.count(0) - 7)
