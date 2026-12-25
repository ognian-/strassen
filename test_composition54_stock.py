"""Independent checks for the exact stock returns of LIV."""

import json
import unittest
from collections import Counter
from itertools import product

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import _signed as s


def saved(panel):
    return json.loads((ARCHIVE / (panel + ".json")).read_text())


def expand(x):
    factors = [s.F[(x >> i) & 127] for i in (0, 7, 14)]
    return Counter(
        {
            (i, j, k): a * b * c * (-1 if x >> 21 else 1)
            for i, a in enumerate(factors[0])
            if a
            for j, b in enumerate(factors[1])
            if b
            for k, c in enumerate(factors[2])
            if c
        }
    )


class Returns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads(s.FILE.read_text())
        cls.pairs = cls.raw["pairs"]
        cls.base = s.source()
        cls.proof = saved("stock")

    def test_dictionary(self):
        for a, b, c in self.pairs:
            self.assertLess(a, b)
            q = expand(a)
            q.update(expand(b))
            self.assertEqual(q, expand(c))
            self.assertEqual(len({frozenset(expand(t)) for t in (a, b, c)}), 3)

    def test_exact(self):
        checks = self.proof["cases"]
        self.assertEqual(len(checks), 21)
        for key in ["circuits", "planar"]:
            for word, L in self.raw[key].items():
                n = int(word)
                W, marks = s.insert(self.base[n], L, self.pairs)
                self.assertEqual(s.ledger(W), {})
                params = s.from_inputs(self.proof["inputs"], n)
                R = s.history(*params, W, marks)
                self.assertEqual(
                    R["terminal"], s.history(*params, self.base[n])["terminal"]
                )
                self.assertEqual(R["peak"], 31)
                if key == "planar":
                    self.assertLessEqual(max(len(axes) for *_, axes in R["records"]), 2)
        self.assertEqual(self.proof["counts"], [[31, 117, 93, 93], [32, 135, 111, 111]])

    def test_deletion(self):
        V = self.raw["circuits"]["538"]
        self.assertEqual(len(V), 4)
        for mask in product((False, True), repeat=4):
            W, _ = s.insert(
                self.base[538], [v for v, t in zip(V, mask) if t], self.pairs
            )
            self.assertEqual(bool(s.ledger(W)), not all(mask))
        U = [s.decode(self.pairs, *q) for q in self.raw["subsequences"]["538"]]
        self.assertEqual((len(U), s.ledger(U)), (412, {}))
        # A payment with its sign flipped must fail even before taking the ledger.
        k, a, x, y, z = U[-1]
        self.assertEqual(a, 1)
        with self.assertRaises(AssertionError):
            s.history(
                *s.from_inputs(self.proof["inputs"], 538),
                U[:-1] + [(k, a, x, y, z ^ s.NEG)],
            )

    def test_projections(self):
        a = saved("axes")
        first = [q for q in a["projection"].values() if "states" in q]
        self.assertEqual(
            [
                len(first),
                sum(q["states"] for q in first),
                sum(q["arcs"] for q in first),
            ],
            [17, 983831, 2522756],
        )
        for w in self.proof["cases"]:
            r = s.ledger(self.base[int(w)])
            self.assertEqual(r[tuple(a["pair"])], -1)
        mid = a["word539"]["midpoint"]
        r = s.ledger(self.base[539])
        self.assertEqual(
            sum(m for (x, y, u), m in r.items() if u == mid and (x ^ y) >> 14 & 127), -1
        )
        for word in self.raw["planar"]:
            self.assertIn("inconclusive", a["projection"][word])
        self.assertEqual(a["ranks"][-1][-3:], [48183984, 46058950, 42003522])
