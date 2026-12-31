"""Independent checks for unmarked and marked transport and braid closure."""

import json
from itertools import product
from math import gcd
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine._edge import MARK, PILOT, A, I, alphabet, smith, tr, word
from composition.fiftynine.boundaries import power
from composition.fiftynine.closures import matrix
from composition.fiftynine.turn import readings
from composition.lix_pilot.tetrahedral import chain, det


def read(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class TestEdge(TestCase):
    def test_pilot_minors(self):
        L, v, _ = read("edge")["example"]
        # The order in the record is product order.
        for w, f in [(v[::-1], 5), (v, 1)]:
            C = chain(w, [L[:2], L[2:]], True)
            self.assertEqual(det(C), -3500)
            self.assertEqual(
                gcd(
                    *(
                        det([row[:j] + row[j + 1 :] for row in C[:i] + C[i + 1 :]])
                        for i, j in product(range(len(C)), repeat=2)
                    )
                ),
                f,
            )

    def test_correlation(self):
        e = read("edge")
        self.assertEqual(e["survey"]["comparisons"][2], [8, 64, 64])
        # Every recorded shortest word actually separates in its own frame.
        for p, d, w, _ in e["lengths"]:
            if w is None:
                self.assertEqual((d**4 + 1) % p, 0)
                continue
            i = next(v for v in range(1, p) if (v * v + 1) % p == 0)
            vals = []
            for s in [w, w[::-1]]:
                x, y = 1, 0
                t = 1
                for c in s:
                    r = i if c == "+" else -i
                    y = (x + y * pow(d, -1, p)) * (1 + r) % p
                    x = x * d * (1 - r) % p
                    t = t * pow(d, -1, p) * (1 + r) % p
                vals.append((x, y, t) == (1, 0, 1))
            self.assertEqual(sum(vals), 1)

    def test_prescribed(self):
        for kit in read("boundaries"):
            self.assertEqual(
                len(kit["rows"]), len({tuple(t) for t, _, _ in kit["rows"]})
            )
            oracle = list(product(*(range(-n, n + 1) for p, k, n, *_ in kit["menu"])))
            self.assertEqual(oracle, [tuple(t) for t, _, _ in kit["rows"]])
            for t, (X, Y, len0, n, m), _ in kit["rows"]:
                self.assertEqual(n + m, len0)
                self.assertEqual((n % kit["order"], m % kit["order"]), (0, 0))
                for i, (p, k, *_) in enumerate(kit["menu"]):

                    def cost(M, p=p, k=k):
                        a, b, c, d = M
                        g = gcd(p**k, a - 1, b, c, d - 1)
                        # At every nonzero gap the determinant is zero
                        # modulo the product of g and the modulus.
                        self.assertEqual(((a - 1) * (d - 1) - b * c) % (g * p**k), 0)
                        return g

                    self.assertEqual(
                        cost(X) * p ** max(0, -t[i]), cost(Y) * p ** max(0, t[i])
                    )

    def test_positive_words(self):
        for k in read("colourbits"):
            self.assertEqual(sum(k["counts"]) % 3, 1)
            for block, s in zip(k["blocks"], [1, -1], strict=True):
                V, w = block
                self.assertEqual(
                    tuple(V),
                    word((1, h, 0, 1) if c == "a" else (1, 0, -h, 1) for c, h in w),
                )
                self.assertEqual(power(V, 1, 3), I)
                self.assertEqual(tr(V) % 2, 1)
                for p, *_ in k["steps"]:
                    H = alphabet(k["link"])[s]
                    self.assertTrue(
                        any(
                            all((t * x - y) % p == 0 for x, y in zip(V, H, strict=True))
                            for t in range(p)
                            if t * t % p == 2
                        )
                    )
            for bits, records in k["records"]:
                for bit, (M, l, r), (p, *_) in zip(
                    bits, records, k["steps"], strict=True
                ):
                    self.assertEqual(
                        (M == list(I), l, r), (bit == 0, p ** (2 - bit), p ** (3 - bit))
                    )

    def test_diagrams(self):
        e = read("colourcheck")
        for family in e["short"] + [e["quartet"]]:
            self.assertEqual(
                sum(c * (-1 if j % 2 else 1) for j, c in family["trace"]),
                tr(matrix(family["readings"][0][0])),
            )
            for w, g, d, sizes in family["readings"]:
                self.assertEqual(smith(matrix(w)), (g, d))
                self.assertEqual(
                    sum(1 if c.islower() else -1 for c in w), family["writhe"]
                )
                self.assertEqual(tr(matrix(w)) % 2, 1)
                self.assertEqual(
                    abs(sum(c * (-1 if j % 2 else 1) for j, c in family["jones"])),
                    g * d,
                )
        self.assertEqual([x[1] for x in e["quartet"]["readings"]], [77, 7, 11, 1])
        self.assertEqual([len(x[0]) for x in e["quartet"]["readings"]], [202] * 4)
        self.assertEqual([i["rows"][-1][0] for i in read("closures")["costs"]], [6, 8])

    def test_communication(self):
        self.assertEqual(tuple(PILOT), (1, 1, -1, 1, -1, -1))
        D, S = readings(I)
        self.assertEqual(D[0][::-1][1:] + D[0][::-1][:1], D[1])
        E, _ = readings(MARK)
        for k in range(1, 6):
            R = [{a % (1 << k) for a in row} for row in E]
            self.assertEqual(R[0].isdisjoint(R[1]), k == 5)
        for row in S:
            self.assertTrue(all((g * d) % 2 for g, d in row))
        self.assertEqual(read("turn")["controls"][0][1][0][0], 50)
        self.assertEqual(readings(A)[0][0], readings(A)[0][1])
