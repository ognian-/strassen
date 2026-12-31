"""Independent product comparisons on damaged integrated and weighted instruments."""

import json
from functools import cache
from itertools import combinations
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftyeight.weightname import E, U, mul, population
from composition.fiftynine._units import pack
from composition.fiftynine.shortmark import histories
from composition.fiftynine.together import masks


def data(s):
    return json.loads((ARCHIVE / (s + ".json")).read_text())


@cache
def repeated(x, k):
    if not k:
        return E
    if k % 2:
        return mul(x, repeated(x, k - 1))
    v = repeated(x, k // 2)
    return mul(v, v)


def product(v, w):
    x = E
    for a, n in zip(v, w, strict=True):
        if n:
            x = mul(x, repeated(a, n))
    return x


def name(P, w):
    X = pack()
    codes = {}
    for i in range(-1, 8):
        s = [k if j != i else 0 for j, k in enumerate(w)]
        for row in P:
            v = sum(X[x] * n for x, n in zip(row, s, strict=True))
            if v not in codes:
                codes[v] = product(row, s)
            else:
                assert codes[v] == product(row, s)
    assert len(set(codes.values())) == len(codes)


class TestWeight(TestCase):
    def test_isolation(self):
        T = list(population())
        pairs = [
            [i, j, [k for k in range(8) if T[i][k] != T[j][k]]]
            for i, j in combinations(range(len(T)), 2)
            if sum(x != y for x, y in zip(T[i], T[j], strict=True)) <= 2
        ]
        r = data("markedweight")
        self.assertEqual(pairs, r["pairs"])
        self.assertEqual([x[0] for x in r["bill"]], list(range(20, 55)))
        self.assertTrue(all(c[1] >= 8 * c[2] for c in r["bill"][:-1]))
        self.assertEqual(r["bill"][-1][-8:], [1, 5, 1, 5, 13, 3, 21, 5])
        self.assertEqual(
            sorted(U.index(11 * x % 30) for x in (11, 13, 17, 19)), [0, 1, 6, 7]
        )
        w = data("hiddenmark")[-1]["weights"]
        v = [w[U.index(11 * x % 30)] for x in U]
        self.assertTrue(all(bool(x) != bool(y) for x, y in zip(v, w, strict=True)))
        self.assertEqual({product(x, w) for x in T}, {product(x, v) for x in T})
        self.assertTrue(any(product(x, w) != product(x, v) for x in T))

    def test_laws(self):
        import numpy as np

        P = population()
        L, R = histories(P)
        orig = masks()
        # Test all claimed parts against the original field products. The
        # comparison uses arbitrary opposing laws in the same part.
        keep = data("hiddenmark")
        a = data("markedweight")["hidden"]
        self.assertEqual([s["minimum"] for s in data("shortmark")], [11, 16])
        self.assertEqual([len(s["all"]["partition"]) for s in keep[:4]], [3] * 4)
        self.assertIsNone(keep[4]["all"]["partition"])
        self.assertEqual(len(keep[5]["all"]["partition"]), 1)
        self.assertEqual(len(a["vectors"]["partition"]), 8)
        self.assertEqual(len(a["all"]["partition"]), 2)
        for t in [*keep, a]:
            w = t["weights"]
            codes = {}
            ys = []
            for i in range(-1, 8):
                row = []
                v = [k if j != i else 0 for j, k in enumerate(w)]
                for x in P:
                    row.append(codes.setdefault(product(x, v), len(codes)))
                ys.append(np.array(row))
            # Every conflicting pair is genuine.
            for i, j, (s, b) in t["vectors"]["conflicts"]:
                self.assertNotEqual(s, b)
                self.assertEqual(ys[i][s], ys[j][b])
            for i, j, (r, h) in t["all"]["conflicts"]:
                z = sum((1 << v) for v in range(30) if ys[i][L[r, v]] != ys[j][R[r, v]])
                self.assertEqual(z, h)
                self.assertTrue(all(z & d != d for d in orig))
            for i, j, (r, k, h) in t["early"]["conflicts"]:
                self.assertLess((h % (1 << k)).bit_count(), {2: 1, 3: 2, 5: 3}[k])
            if t == a:
                for group in t["vectors"]["partition"]:
                    lookup = {}
                    for i in group:
                        for k, c in enumerate(ys[i]):
                            self.assertEqual(lookup.setdefault(c, k), k)
            for i in range(9):
                H = (ys[i][L] != ys[i][R]) @ (1 << np.arange(30))
                ok = H < 0
                for d in orig:
                    ok |= H & d == d
                self.assertEqual(
                    ok.all(), not any(u == v == i for u, v, e in t["all"]["conflicts"])
                )

    def test_primitive_products(self):
        P = population()
        for row in [*data("hiddenmark")[:4], data("markedweight")["hidden"]]:
            name(P, row["weights"])
