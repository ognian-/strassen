"""Independent LXV quartic checks on labels, residue orders and integral actions."""

import json
import unittest
from itertools import combinations, permutations, product
from math import comb, gcd, prod
from pathlib import Path

from composition.sixtyfive import quartic as q
from composition.sixtyfive import quartic_mixed as poles
from composition.sixtyfive import quartic_stock as st
from composition.sixtyfive import quartic_triples as tt
from composition.sixtyfour.quartic import matchings

DATA = Path(__file__).parent / "artifacts/campaign65"


class TestQuartic(unittest.TestCase):
    def test_masks(self):
        raw = json.loads((DATA / "quartic.json").read_text())
        cuts = raw["cuts"]
        self.assertEqual(len(cuts), 24)
        for R in cuts:
            self.assertEqual(len(R), 8)
            self.assertTrue(all(c.bit_count() == 4 for c in R))
            for k in (4, 6):
                for sites in combinations(range(8), k):
                    d = sum(sum((c >> s) & 1 for s in sites) == k // 2 for c in R)
                    self.assertGreaterEqual(d, 1 + k // 2)

    def test_sign_test(self):
        # Each of the two ratio groups must split into identical pairs.
        for C, D in [(15, 51), (15, 23), (15, 15)]:
            for t in (15, 51, 63, 255):
                if not (q.balanced(t, C) and q.balanced(t, D)):
                    continue
                V = t & (C ^ D)
                for h in range(256):
                    signs = [
                        ((C >> i & 1) - (D >> i & 1) + 2 * (h >> i & 1)) % 4
                        for i in range(8)
                        if t >> i & 1
                    ]
                    pairs = all(signs.count(x) % 2 == 0 for x in range(4))
                    self.assertEqual(
                        pairs,
                        (h & (t ^ V)).bit_count() % 2 == 0
                        and (h & V).bit_count() % 2 == V.bit_count() // 2 % 2,
                    )

    def test_crossing_products(self):
        # All matchings, including crossing ones, through size six.
        # Work in the field of 41 elements with sqrt(-1)=9.
        for T in [(0, 1, 3, 4), (0, 1, 2, 3, 4, 6), (0, 2, 4, 5, 6, 7)]:
            pivots = {}
            for c, h in q.PANEL:
                if 2 * sum(c >> j & 1 for j in T) != len(T):
                    continue
                for M in matchings(T):
                    poly = {0: 1}
                    for a, b in M:
                        poly = {
                            k | (1 << j): v
                            * ((-1) ** ((j == b) + (h >> j & 1)))
                            * (9 ** (c >> j & 1))
                            % 41
                            for k, v in poly.items()
                            for j in (a, b)
                        }
                    while poly:
                        k = max(poly)
                        if k not in pivots:
                            t = pow(poly[k], -1, 41)
                            pivots[k] = {j: v * t % 41 for j, v in poly.items()}
                            break
                        scale = poly[k]
                        for j, x in pivots[k].items():
                            v = (poly.get(j, 0) - scale * x) % 41
                            if v:
                                poly[j] = v
                            else:
                                poly.pop(j, None)
            self.assertEqual(len(pivots), comb(len(T), len(T) // 2))

    def test_poles(self):
        # Demand exactly the exponent pattern 2,2,2,2,0,... at the stated order.
        for j, (f, g, coefficient) in enumerate(
            zip(poles.EXAMPLES, ["zww", "ww", "w", ""], [1, 3, 36, 432], strict=True), 1
        ):
            s = 0
            for terms in product(f, repeat=j):
                text = g + "".join(a for a, _ in terms)
                if any(text.count(c) % 4 != 2 for c in "xyzw"):
                    continue
                s += prod(u for _, u in terms) * prod(
                    i for c in "xyzw" for i in range(3, text.count(c), 4)
                )
            self.assertEqual(s, coefficient)

    def test_radical(self):
        # Coordinates v,p,q,u using the intersection table directly.
        columns = [
            (0, 64, 64, -64),
            (-64, 0, 0, -32),
            (-64, 0, 0, -32),
            (64, 32, 32, 0),
        ]

        def convert(x):
            v, p, w, u = x
            return 2 * v + p + w, 2 * v + u, -v, -w

        for x in product(range(2), repeat=4):
            for j, name in enumerate("XADZ"):
                m = (
                    sum(a * b for a, b in zip(columns[j], x, strict=True))
                    // (64, 32, 32, 16)[j]
                )
                target = convert(tuple(y + (i == j) * m for i, y in enumerate(x)))
                self.assertEqual(target, st.letter(name, convert(x)))

    def test_integral_loss(self):
        # A single scalar on the six-letter words proving a quotient of
        # order at least 63. Keep the two original zero sites in its labels.
        alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_"
        code = (
            "00000000000000012Z9hovIBCF2EElUTv3v8d9icBGzA1JviV3i_ce88maSt00000Q59h1"
            "zUvuyA37cg0WpYGZI4o6Vvs_QPr3swVZgLPlpUs1YcTautJfWz_CHnwa60JW5AqmVnWZE4"
            "9jz9eVV1TcsxJVtmSllxk0TU0V128Yu5Xhng3zCzHzHBtd7Py9NfzT7PDihmLgXojW66UH"
            "00000Xp1BCAZ0G4pVi6J0E_nsdQrePIm_4WmeecpwtgyAUhzqon_544KmkxJ02Ms2MsOuD"
            "auPwRlwRlnUcsJl0UWo0ojHZm5IaggzByvJZ0cnVjUHiVGL8u7FV5InUp4WRMcERjFbYn4"
            "EfUGLPyYha9EN9Meu6iUzBBOtiyrt5JYOwJC3qCOpcefBgCDkdLXcID6U3oQlO6e5sMcQz"
            "n8WrzGbFlqP34fYwaJxWF9foED5rcgIo6mqBFv6pIMGpih7SljatcO7Q8sAg_i6A9iDCdL"
            "eXRVAaJfD6UPYNSNsz9QosNSSkC6fkJfw8_xJgg1_83F7Yoh4Z387efgMkHz7rMa8VM4lv"
        )
        words = [
            w for w in product((-1, 0, 1), repeat=8) if w.count(1) == w.count(-1) == 3
        ]
        charges = dict(zip(words, map(alphabet.index, code), strict=True))

        def evaluations(code):
            i, j, k, m, n = map(int, code)
            for outside in product((-1, 0, 1), repeat=5):
                if outside.count(1) != 2 or outside.count(-1) != 2:
                    continue
                total = 0
                for a, b, c in permutations((-1, 0, 1)):
                    z = iter(outside)
                    triple = {i: a, j: b, k: c}
                    w = tuple(triple[t] if t in triple else next(z) for t in range(8))
                    sign = (
                        -1 if (a, b, c) in [(-1, 1, 0), (1, 0, -1), (0, -1, 1)] else 1
                    )
                    total += sign * (1 if (m * b + n * c) % 4 == 0 else -1) * charges[w]
                yield total % 63

        self.assertTrue(all(not any(evaluations(name)) for name in tt.REAL))
        self.assertEqual(gcd(63, *evaluations("01220")), 1)
        record = json.loads((DATA / "quartic_odd.json").read_text())
        for field, target in [("real", 63), ("gaussian", 1)]:
            v = gcd(*record[field][-1][-1])
            self.assertEqual(v // (v & -v), target**2)

    def test_triangle(self):
        for sites, pivot, phases in [
            ([0, 2, 5], 4, {0: 0, 2: 2, 5: 0}),
            ([1, 4, 5], 0, {1: 0, 4: 3, 5: 1}),
        ]:
            plus, minus = tt.triple_mask(sites, pivot, phases)
            for index in range(0, 2187, 7):
                labels = (0, *((index // 3**j) % 3 for j in range(6, -1, -1)))

                def difference(a, b, q, labels=labels):
                    u = (labels[a] - labels[b] - q) % 4
                    return int(u == 1) - int(u == 0)

                value = 0
                for n in range(3):
                    a, b, c = sites[n:] + sites[:n]
                    for i, j in product((0, -1), (0, 2)):
                        value += difference(
                            a, b, i + phases[a] - phases[b]
                        ) * difference(c, pivot, j + phases[c])
                self.assertEqual(
                    value, 2 * ((plus >> index & 1) - (minus >> index & 1))
                )

    def test_stock(self):
        raw = json.loads((DATA / "quartic_stock.json").read_text())
        self.assertEqual([j for j, k, _ in raw["drops"] if k != 1107], [9])
        self.assertEqual(
            [v for (i, j, t), v in raw["repairs"] if (i, j) == (0, 2)], [0, 2, 1, 2]
        )
        self.assertEqual(sum(v for _, v in raw["counts"]), 112)
        self.assertEqual(
            [r[-1] for r in raw["motion"][1]], [[7, 15], [49, 225], [7, 15]]
        )


if __name__ == "__main__":
    unittest.main()
