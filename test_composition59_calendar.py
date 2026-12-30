"""Replay the three dates and check the arithmetic boundary certificates."""

import unittest
from decimal import Decimal as D
from decimal import localcontext
from fractions import Fraction
from itertools import product

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyfive.oddmotion import mask, rows
from composition.fortyseven.common import past


def decimal(x):
    y = Fraction(x)
    return D(y.numerator) / D(y.denominator)


class Calendar(unittest.TestCase):
    def test_repairs(self):
        sites, X, _, _ = rows(8)
        row = {mask(t): tuple(map(int, v)) for t, v in zip(sites, X, strict=True)}
        for end, data in past(59, "calendar")["menus"].items():
            ref = past(57, "erased")["ends"][int(end) - 1]
            self.assertEqual([x[0] for x in data["forward"]], list(range(-1, 30)))
            for key, (path, served) in data["words"].items():
                a = list(range(16))
                log = []
                for i in ref["word"] + path:
                    if i == -1:
                        break
                    a[i], a[i + 1] = a[i + 1], a[i]
                    self.assertLessEqual(
                        sum(x > y for k, x in enumerate(a) for y in a[k + 1 :]), 13
                    )
                    log.append(row[mask((a + a)[i + 1 : i + 9])])
                for j, label in data["forward"]:
                    if label not in key[1].replace("*", "uv"):
                        continue
                    self.assertTrue(served >> (j + 1) & 1)
                    self.assertEqual(len(log) - 32, len(ref["costs"][j + 1][1]))
                    offset = ref["dates"].index(j)
                    remaining = log[:offset] + log[offset + 1 :]
                    self.assertEqual(
                        hermite_normal_form(Matrix(remaining).T), Matrix.eye(30)
                    )

    def test_cover_every_pair(self):
        data = past(59, "calendar")
        for panel, alphabet, L in [
            (data["full"][1], "abcdefuv", [64, 59, 55, 52, 50, 49]),
            (data["restricted"], "afuv", [16, 13, 12, 11, 10, 9]),
        ]:
            self.assertEqual([q[1] for q in panel["efficient"]], L)
            bank = data["menus"]["3"]["words"]
            requests = set(product(alphabet, repeat=2))
            for e, l, codes in panel["efficient"]:
                first = set()
                second = set()
                last = set()
                served = set()
                for pair, answer in codes:
                    words = [bank[i + j][0] for i, j in zip(pair, answer, strict=True)]
                    first.add(tuple(w[0] for w in words))
                    second.add(tuple(tuple(w[:2]) for w in words))
                    last.add(tuple(map(tuple, words)))
                    served.update(product(*(k.replace("*", "uv") for k in answer)))
                self.assertEqual([len(first), len(second), len(last)], [4, e, l])
                self.assertEqual(served, requests)

    def test_duals(self):
        with localcontext() as ctx:
            ctx.prec = 50
            for sample in past(59, "support"):
                t, xs = sample["dual"]
                t = decimal(t)
                z = list(map(decimal, xs))
                for indices in ("0126", "12346", "23457"):
                    self.assertLessEqual(
                        sum(z[int(i)] ** (1 / (1 - t)) for i in indices), 1
                    )
                self.assertLessEqual(z[6] + z[7], 1)
                E, L = map(decimal, sample["exclude"])
                self.assertGreater(sum(z), E ** (1 - t) * L**t)

    def test_interpolation(self):
        with localcontext() as ctx:
            ctx.prec = 45
            alarm = past(59, "alarms")
            us, vs = map(decimal, alarm["inside"])

            def all_segments(seg, E, L, hole=False):
                last = D(0)
                for data in seg:
                    a, b, k, r = map(decimal, data)
                    if hole and last == us:
                        last = vs
                    self.assertEqual(a, last)
                    self.assertLess(a, b)
                    last = b
                    allocation = [
                        [1, k, k / 2, 0, 0, 0, k * r, 0],
                        [
                            0,
                            1 - k,
                            (1 - k) / 2,
                            (1 - k) / (2 - k),
                            (1 - k) / (2 - k),
                            0,
                            (1 - k) * r,
                            0,
                        ],
                        [0, 0, D(".5"), 1 / (2 - k), 1 / (2 - k), 1, 0, r],
                        [0, 0, 0, 0, 0, 0, 1 - r, 1 - r],
                    ]
                    for col in zip(*allocation, strict=True):
                        self.assertLess(abs(1 - sum(col)), D("1e-40"))
                        self.assertGreaterEqual(min(col), 0)
                    for t in (a, b):
                        cost = 1 - r
                        for z in allocation[:3]:
                            cost += (
                                max(z)
                                if not t
                                else sum(D(y) ** (1 / t) for y in z) ** t
                            )
                        self.assertLessEqual(cost, E ** (1 - t) * L**t + D("1e-39"))
                self.assertEqual(last, 1)

            for x in past(59, "support"):
                all_segments(x["segments"], *map(decimal, x["include"]))
            all_segments(alarm["outside"], D(2), D("7.4969"), True)

    def test_alarms(self):
        data = past(59, "calendar")["menus"]["3"]["menus"]
        # On the second source only a,c,d,f,u survive.
        for (i, _), s, choices in data:
            letters = set(s) & set("acdfu")
            if i == 4:
                self.assertFalse({"a", "d"} <= letters)
            if i == 11 and "u" in letters:
                self.assertEqual(letters, {"u"})
            if s in {"abcu", "bcdeu", "cdefv", "uv"}:
                self.assertEqual(i in (4, 12), "v" not in s)
                self.assertEqual(len(choices), 1)
