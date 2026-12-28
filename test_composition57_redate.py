"""Recreate return bills from the physical vertices and missing dates."""

import unittest
from itertools import combinations

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyseven._cover import minimum
from composition.fiftysix import itinerary as it
from composition.fortyseven.common import past


class Redate(unittest.TestCase):
    def test_cover(self):
        actions = [7, 12, 16, 19, 21, 24, 10]
        for target in range(32):
            result, _ = minimum(actions, target)
            self.assertIsNotNone(result)

            def hits(indices, goal=target):
                for i in indices:
                    goal &= ~actions[i]
                return not goal

            self.assertTrue(hits(result))
            if result:
                self.assertFalse(
                    any(
                        hits(w)
                        for w in combinations(range(len(actions)), len(result) - 1)
                    )
                )
        self.assertEqual(minimum([2, 4], 7), (None, 1))

    def test_ternary(self):
        src = past(56, "rebase")["boards"][-1]
        a = past(57, "redate")["boards"][-1]
        rows = it.setup(8)[3]
        old = src["word"]
        initial = [v for _, v, _, _ in it.walk(8, rows, old)]

        def generated(matrix):
            return hermite_normal_form(Matrix(matrix).T) == eye(30)

        self.assertFalse(generated(initial))
        target = a["late"]
        late = [v for _, v, _, _ in it.walk(8, rows, target["moves"])]
        self.assertFalse(generated(initial + late[:-1]))
        self.assertTrue(generated(initial + late))
        self.assertEqual((len(a["odd"]), len(late)), (43, 5))
        for mode in ("direct", "return"):
            spare = []
            for j, k in a[mode]["plan"]:
                visible = list(it.walk(8, rows, old[:j] + [k, k] + old[j:]))
                self.assertEqual(visible[-1][0], 0)
                self.assertLessEqual(max(e[0] for e in visible), 16)
                spare.append(visible[j][1])
                if mode == "return":
                    spare.append(visible[j + 1][1])
            for i in range(len(old)):
                self.assertTrue(generated(initial[:i] + initial[i + 1 :] + spare))

    def test_lost_sign(self):
        boards = past(57, "redate")["boards"]
        for v in boards[:2]:
            self.assertEqual(v["opposite"].count(0), 20)
        for v in boards[2:]:
            self.assertEqual(set(v["opposite"]), {v["index"]})
