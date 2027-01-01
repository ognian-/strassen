from collections import Counter
from itertools import combinations, product
from math import gcd, prod
from unittest import TestCase

from composition.fiftynine.middle import diagrams
from composition.sixtyone.calibrations import old


def det(matrix):
    M = [list(r) for r in matrix]
    sign = p = 1
    n = len(M)
    for k in range(n - 1):
        for i in range(k, n):
            if M[i][k]:
                break
        else:
            return 0
        if k != i:
            M[i], M[k] = M[k], M[i]
            sign = -sign
        a = M[k][k]
        for j in range(k + 1, n):
            for l in range(k + 1, n):
                M[j][l] = (a * M[j][l] - M[k][l] * M[j][k]) // p
        p = a
    return sign * M[-1][-1]


def coeff(s):
    return [prod(int(i in s) - int(j in s) for i, j in p) for p in diagrams(len(s))]


class Ruler(TestCase):
    def minors(self, panel, minors):
        covered = set()
        for *dropped, d in minors:
            m = [coeff(s) for i, s in enumerate(panel) if i not in dropped]
            self.assertEqual(len(m), len(m[0]))
            self.assertEqual(det(m), d)
            self.assertEqual(abs(d), 1)
            covered.update(dropped)
        return covered

    def test_polarization(self):
        for row in old(61, "rulermiddle"):
            n = row["n"]
            self.assertEqual(
                [len(x["panel"]) for x in row["plans"]],
                [6, 9, 9] if n == 3 else [15, 21, 22],
            )
            self.assertEqual(abs(det(row["gram"])), prod(row["smith"]))
            self.assertEqual(row["smith"][-1], 12 if n == 3 else 60)
            for x in row["plans"]:
                for j, cert in zip(x["heavy"], x["bases"], strict=True):
                    unscaled = [i for i, s in enumerate(x["panel"]) if j not in s]
                    compact = [
                        [*[unscaled.index(i) for i in r[:-1]], r[-1]] for r in cert
                    ]
                    covered = self.minors([x["panel"][i] for i in unscaled], compact)
                    self.assertEqual(covered, set(range(len(unscaled))))

    def test_anchor(self):
        for n, r in enumerate(old(61, "ruleranchor"), 3):
            m = len(r["plates"])
            self.assertEqual(m, 6 if n == 3 else 16)
            for i, cert in enumerate(r["bases"], 2 * n - 2):
                self.assertEqual(
                    self.minors([s + [i] for s in r["plates"]], cert), set(range(m))
                )
            self.assertEqual(
                r["ranks"][1][2], [0, 5, 2, 0, 5] if n == 3 else [0, 14, 5, 14, 14]
            )
        self.assertEqual(
            [
                sum((x & y).bit_count() % 2 for y in range(64) if y.bit_count() == 3)
                for x in [0, 1, 3, 7, 15, 31, 63]
            ],
            [0, 10, 12, 10, 8, 10, 20],
        )

    def test_circuit(self):
        data = old(61, "rulerpanel")
        masks = [1 << i for i in range(8)]
        cols = masks + [a + b for a, b in combinations(masks, 2)]
        M = [[int(k & c == c) for c in cols] for k, _ in data["relation"]]
        self.assertEqual(abs(det(M[1:])), 1)
        for c in cols:
            self.assertEqual(sum(v for k, v in data["relation"] if k & c == c), 0)
        self.assertEqual(
            [max(data["prices"][k]) for k in ("ones", "balanced", "triple")], [12, 4, 2]
        )
        for i, j in combinations(range(8), 2):
            self.assertEqual(gcd(*(v[i] * v[j] for v in data["extras"])), 1)
        self.assertEqual(set(data["cone"]["smith"]), {1, 4})
        self.assertEqual(abs(det([r[:-1] for r in data["cone"]["gram"][:-1]])), 16)

    def test_expansion(self):
        data = old(61, "rulercm")
        history = Counter()
        for c, P, Q in data["divisors"]:
            self.assertEqual(sorted(i for pair in P + Q for i in pair), list(range(8)))
            for bits in product(range(2), repeat=4):
                indexes = [pair[b] for pair, b in zip(P, bits, strict=False)]
                indexes += [
                    i
                    for pair, b in zip(Q, bits[len(P) :], strict=True)
                    if b
                    for i in pair
                ]
                history[sum(1 << i for i in indexes)] += c * (-1) ** bits[
                    : len(P)
                ].count(0)
        self.assertEqual(history, Counter(dict(data["terms"])))
        self.assertEqual([x[-1] for x in data["prices"]], [128, 128, 256])
        for L in data["lifts"]:
            self.assertTrue(all((sum(t[:4]) - sum(t[4:])) % 4 == 1 for t in L))
        for u in (0, 1):
            orbit = {
                tuple(sorted([a, (a + 1) % 4 if u else 12, 4 + b, 8 + c]))
                for a, b, c in product(range(4), repeat=3)
            }
            self.assertEqual(len(orbit), 64)
        self.assertEqual(set(dict(data["terms"]).values()), {-1, 1})

    def test_character_damage(self):
        tags = [0, 14, 13, 15, 4, 8, 12, 12]
        balanced = []
        for k in range(16):
            p = [(x & k).bit_count() % 2 for x in tags]
            if sum(p[:4]) == sum(p[4:]):
                balanced.append(k)
        self.assertEqual(balanced, [0, 4, 8, 13, 14, 15])
        for drop in (13, 14, 15):
            b, c = [m for m in (13, 14, 15) if m != drop]
            self.assertNotEqual(b ^ c, 0)
            self.assertNotIn(12, [b, c])
