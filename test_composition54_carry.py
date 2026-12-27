"""Independent checks for recorded-wire prices, carries and their packing."""

from itertools import combinations, product
from math import comb, prod
from unittest import TestCase

import numpy as np
from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.fiftyfour.common import past
from composition.fiftyfour.wirealphabets import NO, WITNESSES, contains
from composition.fiftyfour.wireprices import chain
from composition.twelve.digits import modular_rank


def rank(rows):
    return modular_rank([list(map(int, r)) for r in rows], 7)


def all_rows(shape):
    words = list(product(*(range(n) for n in shape)))
    v = np.array(words)
    u = [
        [(v[:, i] == j).astype(int) for j in range(n - 1)] for i, n in enumerate(shape)
    ]
    # Omit the last symbol, including for the last letter in the carry test.
    return v, np.vstack(
        [
            np.ones(len(words), dtype=int),
            *[x for a in u for x in a],
            *[x * y for a, b in combinations(u, 2) for x in a for y in b],
        ]
    )


class Prices(TestCase):
    def test_tied_ideals(self):
        # The top cell ties at the first price. At the second even the bottom ties.
        v = chain({(0,): (4, 2), (1,): (1, 1)}, check=True)
        self.assertEqual(v["levels"], [[(0,), (1,)], [(0,)], []])
        self.assertEqual(v["loads"], [3, 2])

    def test_first_block(self):
        p = past(54, "wireprices")["mixed"]
        self.assertEqual(p["blocks"], 61440)
        self.assertEqual(p["by_price"], [[2, 61439], [3, 1]])
        self.assertEqual(sum(p["eligibility"]), 36**14)
        self.assertEqual(p["linear"], 36**14 + p["loads"][1] + 2 * p["loads"][2])
        self.assertEqual(
            p["eligibility"][-1],
            prod([7, 9, 10, 11, 11, 24, 29, 36, 36, 36, 36]) * (18**3 + 9 * 18**2),
        )
        self.assertEqual(
            p["first"]["deficit"],
            [804252413809152000, 402126141941691750, 22909656060, 0],
        )

    def test_exhaustion(self):
        v = past(54, "wireedges")
        self.assertEqual(sum(x["tested"] for x in v["lists"]), 26973)
        self.assertEqual(sum(x["tests"] for x in v["profiles"]), 386382)
        self.assertEqual(sum(x["optimal"] for x in v["profiles"]), 36754)
        for u, w, k, A, B in v["lists"][0]["costly_pairs"]:
            self.assertEqual(
                (u[1], A ^ B, A.bit_count(), B.bit_count()), (w[1], 63, 3, k)
            )
            self.assertTrue(B >> w[1] & 1 and B >> (w[1] + 3) & 1)


class Carry(TestCase):
    def test_smith_augmentation(self):
        # Full tensor product of physical indicator rows over the integers.
        a = (1, 1, 1, 1, 3, 3, 3)
        v = [
            j
            for j in range(128)
            if sum(w * (j >> i & 1) for i, w in enumerate(a)) % 7 == 3
        ]

        def smith(s):
            m = Matrix(
                [
                    [7 ** i.bit_count() if j & i == i else 0 for j in s]
                    for i in range(128)
                ]
            )
            return list(smith_normal_form(m, domain=ZZ).diagonal())

        self.assertEqual(smith(v), [1] + [7] * 6 + [49] * 7)
        self.assertEqual(smith(v + [0]), [1] + [7] * 7 + [49] * 6 + [343])
        low = [[1] + [j >> i & 1 for i in range(7)] for j in v]
        self.assertEqual(rank(low), 7)
        for j in set(range(128)) - set(v):
            self.assertEqual(rank(low + [[1] + [j >> i & 1 for i in range(7)]]), 8)

    def test_alphabets(self):
        p = past(54, "wirealphabets")
        shapes = [tuple(map(len, u)) for u, b in WITNESSES]
        self.assertEqual(len(shapes), 6)
        for i, s in enumerate(shapes):
            self.assertFalse(any(contains(s, t) for t in shapes[:i] + shapes[i + 1 :]))
            self.assertFalse(any(contains(t, s) for t in NO))
        self.assertEqual(sum(x["checked"] for x in p["negative"]), 560)
        self.assertEqual([sum(w.values()) for k, w in p["census"]], [252, 462])
        for o in p["positive"]:
            v, A = all_rows(o["shape"])
            h = (
                sum(np.array(list(map(int, t)))[x] for x, t in zip(v.T, o["letters"]))
                - o["b"]
            )
            keep = h % 7 == 0
            self.assertEqual(rank(A[:, keep]), o["initial"])
            self.assertEqual(
                rank(np.vstack([A[:, keep], h[keep] // 7])), o["initial"] + 1
            )

    def test_seven_orbits(self):
        p = past(54, "wireminimal")
        self.assertEqual([x["increased"] for x in p["scans"]], [0] * 6 + [6, 99, 313])
        self.assertEqual(
            [
                (len(q["sets"]), len(q["extensions"]))
                for v in p["seven"]
                for q in v["orbits"]
            ],
            [(1, 0), (6, 2), (6, 2)],
        )
        for k in p["seven"]:
            for o in k["orbits"]:
                for s in o["sets"]:
                    A = np.array(k["pairs"])[s]
                    value = (A @ k["a"]) // 7
                    self.assertEqual(rank(A), 6)
                    self.assertEqual(rank(np.column_stack([A, value])), 7)

    def test_integer_batches(self):
        for name, shape in (
            ("wireseven", [2] * 6 + [5]),
            ("wirebinary", [2] * 10),
            ("wirecarry", [2] * 9 + [3]),
            ("wirefive", [2, 3, 4, 4, 4]),
        ):
            p = past(54, name)
            if name == "wireseven":
                sets = p["large"]["batches"]
                S = p["core"] + p["extra"]
            elif name == "wirefive":
                sets = p["profiles"][0]["batches"]
                S = p["last"]["last"]
            else:
                sets = p.get("basis", p.get("batches"))
                S = p["last"]
            self.assertEqual(
                sorted(S + [x for g in sets for x in g]), list(range(prod(shape)))
            )
            V, A = all_rows(shape)
            self.assertEqual(rank(A[:, S]), len(S) - 1)
            for batch in sets:
                self.assertEqual(len(batch), len(A))
                self.assertEqual(rank(A[:, batch]), len(A))
            if name == "wirefive":
                h = (
                    sum(
                        np.array(list(map(int, t)))[x]
                        for x, t in zip(V[S].T, ["01", "013", "0150", "0134", "0134"])
                    )
                    - 2
                )
            elif name == "wirecarry":
                h = V[S, :9].sum(axis=1) - 1
            else:
                bits = (V[S] == 1).astype(int)
                h = bits[:, :4].sum(axis=1) + 3 * bits[:, 4:7].sum(axis=1) - 3
                if name == "wirebinary":
                    h += bits[:, 7]
            self.assertFalse((h % 7).any())
            self.assertEqual(rank(np.vstack([A[:, S], h // 7])), len(S))

    def test_threshold(self):
        p = past(54, "wirebinary")
        for n, r, a, m, y in p["lengths"]:
            self.assertEqual((1 + n + comb(n, 2), a * r + m), (r, 2**n))
            self.assertEqual(14 <= m <= 1 + comb(n, 2), y)
        self.assertEqual(
            [n for n, _, _, _, x in p["lengths"] if x][:4], [10, 11, 12, 14]
        )
        self.assertEqual(dict(p["through_1024"])["works"], 997)
