"""Independent finite controls for the LXIV quartic constructions."""

import json
import unittest
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path

from composition.sixtyfour import quartic as q
from composition.sixtyfour import quartic_loss as loss
from composition.sixtyfour import quartic_quadric as quad
from composition.sixtytwo.quartic import modular_rank, words

BASE = Path(__file__).parent / "artifacts/campaign64"


def ledger(label=""):
    return json.loads((BASE / f"quartic{label}.json").read_text())


def coefficient_row(code):
    a, b, c, u, v = map(int, code)
    for negative, zero, positive in permutations([a, b, c]):
        inv = sum(x > y for x, y in combinations([negative, zero, positive], 2))
        power = {a: 0, b: u, c: v}
        yield (
            (negative, positive),
            (-1) ** inv * 2 ** ((power[positive] - power[negative]) % 4),
        )


class TestQuartic(unittest.TestCase):
    def test_sector(self):
        for key, menu in (("real", q.REAL), ("gaussian", q.GAUSSIAN)):
            score = modular_rank(map(coefficient_row, menu), p=5)
            self.assertEqual(score, len(menu))
            self.assertEqual(ledger()[key][0], score)
            self.assertEqual(q.rank_five(q.triple_rows(menu, 1), 56), score)
        self.assertTrue(all(int(k) % 2 == 0 for s in q.REAL for k in s[-2:]))
        self.assertEqual(
            {s[:3] for s in q.GAUSSIAN},
            {"".join(c) for c in combinations("01234567", 3)},
        )

    def test_pham(self):
        # The first plane on 01 has all phases zero and pairs consecutive sites.
        low, high = next(q.pham_planes((0, 1, 0)))
        for j, tail in enumerate(product(range(3), repeat=7)):
            w = (0, *tail)
            sign = 1
            for i in range(0, 8, 2):
                sign *= [-1, 1, 0, 0][(w[i] - w[i + 1]) % 4]
            self.assertEqual((low >> j & 1) + 2 * (high >> j & 1), sign % 4)
        pivots = {}
        halves = []
        q.extend(pivots, halves, [(0, 1, 0)])
        self.assertEqual(q.two_ranks(pivots, halves), (141, 141))
        # One parity dependency supplies an extra half on a two-coordinate toy.
        self.assertEqual(q.two_ranks({1: (3, 0)}, [1]), (1, 2))
        self.assertEqual(ledger()["betti"]["13"], [1106, 1107])

    def test_return(self):
        for sign, w in zip((1, -1), ledger()["gluing"]["returns"], strict=True):
            self.assertEqual([w[0] + 1, *w[1:]], [2 * sign * t for t in (-1, 1, 2)])
        for n, g, r, d, e in ledger()["gluing"]["counts"]:
            self.assertEqual(2 - 2 * g, 2 * n - n * (n - 1))
            self.assertEqual((r, d, e), (729 * n - 183, 2**n - 1, 2**n))

    def test_lost(self):
        record = ledger("_loss")
        self.assertEqual(record["twelve"], [129, 118, 3612])
        self.assertEqual(
            [r["remaining"] for r in record["phases"]],
            [[[[1, 5, 2], [4, 5, 2]]], [[[1, 5, 1], [4, 5, 1]]], []],
        )
        self.assertEqual(record["common"], [[1107] * 14] * 3)
        pivots = {}
        keep = q.FIXED[:6] + q.FIXED[7:] + [(1, 4, 3)]
        for edge in keep:
            loss.insert(pivots, edge)
        vector, aux = loss.revive(pivots, loss.SEEDS[(1, 2, 3), 6].split()[0])
        w = list(words())
        self.assertTrue(any(x or y for x, y in vector.values()))
        for i, j, p in (*keep, *aux):
            rows = {}
            for k, xy in vector.items():
                if w[k][i] + w[k][j]:
                    continue
                tag = w[k][:i] + w[k][i + 1 : j] + w[k][j + 1 :]
                rows[tag] = rows.get(tag, 0) + complex(*xy) * (1j) ** (
                    [0, p + 1, 2 * p + 1][1 - w[k][i]] % 4
                )
            self.assertTrue(all(z == 0 for z in rows.values()))

    def test_leading(self):
        record = ledger("_quadric")
        for a, b, n in record["leading"]:
            # Inclusion-exclusion using the number of bounded compositions.
            def count(left, right):
                f = [1]
                for i in range(8):
                    f = [
                        sum(
                            f[j - k]
                            for k in range(left.count(i), 3 - right.count(i))
                            if 0 <= j - k < len(f)
                        )
                        for j in range(len(f) + 2)
                    ]
                return f[8]

            self.assertEqual(
                n, count([], []) - count(a, []) - count([], b) + count(a, b)
            )
        self.assertEqual(max(max(t) for t in record["one_group"]), 183)
        self.assertEqual(record["binomial"], [1094, 133, 1107])
        self.assertEqual(len({max(x[0] for x in h) for h in quad.HOLES}), 4)

    def test_overlap(self):
        scores = []
        for n in range(5):

            def common(j, l, n=n):
                factors = (j, n - j, l, n - l)
                choices = product(*(range(i + 1) for i in factors))
                answer = 0
                for a, b, c, d in choices:
                    if a + b != c + d or (a + c) % 2:
                        continue
                    m = 1
                    for i, k in zip(factors, (a, b, c, d), strict=True):
                        m *= comb(i, k)
                    answer += (
                        m
                        * len(quad.noncrossing(tuple(range(a + c))))
                        * len(quad.noncrossing(tuple(range(b + d))))
                    )
                return answer

            scores.append(min(common(j, l) for j, l in product(range(n + 1), repeat=2)))
        self.assertEqual(scores, [1, 1, 2, 9, 41])

    def test_three_rows(self):
        # On three independent coordinates no affine correction cancels the obstruction.
        bits = list(product(range(2), repeat=3))
        obstruction = [(a * b + a * c + b * c) % 2 for a, b, c in bits]
        for x, y, z, t in product(range(2), repeat=4):
            self.assertNotEqual(
                obstruction, [(x * a + y * b + z * c + t) % 2 for a, b, c in bits]
            )
