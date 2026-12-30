"""Check both new triangular controllers and all physical completions."""

import unittest
from itertools import product

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyfive.oddmotion import mask, rows
from composition.fortyseven.common import past
from test_composition58_first import faces, plans


class TestRefinements(unittest.TestCase):
    def test_orders(self):
        sites, X, _, _ = rows(8)
        readings = {mask(t): tuple(map(int, v)) for t, v in zip(sites, X, strict=True)}
        for e, res in zip((0, 2), past(58, "reverse"), strict=True):
            end = past(57, "erased")["ends"][e]
            leaves = res["witness"]
            self.assertEqual(len(leaves), res["terminal"])
            self.assertEqual(len({tuple(w[:2]) for w in leaves}), res["minimum"])
            self.assertEqual(res["minimum"], len(res["packing"]))
            missing = set(range(-1, 30))
            for w in leaves:
                p = list(range(16))
                log = []
                for i in end["word"] + w:
                    if i == -1:
                        break
                    p[i], p[i + 1] = p[i + 1], p[i]
                    self.assertLessEqual(
                        sum(a > b for j, a in enumerate(p) for b in p[j + 1 :]), 13
                    )
                    log.append(readings[mask((p + p)[i + 1 : i + 9])])
                for i in sorted(missing):
                    if len(log) - 32 != len(end["costs"][i + 1][1]):
                        continue
                    t = end["dates"].index(i)
                    if hermite_normal_form(
                        Matrix(log[:t] + log[t + 1 :]).T
                    ) == Matrix.eye(30):
                        missing.remove(i)
            self.assertFalse(missing)

    def test_joint(self):
        pair = past(58, "paired")
        self.assertEqual((pair["covers"], pair["price"]), (45, 15))
        u = frozenset("abcdef")
        lines = list(map(frozenset, ("abc", "ade", "bdf")))
        requests = [plans(u, lines, c) for k in range(7) for c in faces(u, k)]

        def menu(paths, early, late):
            self.assertEqual(len({tuple(p) for p, q in paths}), early)
            self.assertEqual(len(paths), late)
            seen = set()
            for p, q in paths:
                answers = []
                for a, b in zip(p, q, strict=True):
                    self.assertTrue(
                        len(set(a)) == 2 and len(set(b)) == 3 and set(a) < set(b)
                    )
                    answers.append(
                        [
                            j
                            for j, opts in enumerate(requests)
                            if any(t.isdisjoint(b) for t in opts)
                        ]
                    )
                seen.update(product(*answers))
            self.assertEqual(len(seen), 64**2)

        menu(pair["paths"], 4, 15)
        other = []
        for a in ("adc", "adf", "bea", "bec"):
            for b in (
                ("abe", "adf", "bcd") if a[0] == "a" else ("adc", "adf", "bea", "bec")
            ):
                other.append([(a[:2], b[:2]), (a, b)])
        menu(other, 5, 14)
