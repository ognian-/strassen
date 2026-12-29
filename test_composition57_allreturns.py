"""Independent orders, origin tests and simultaneous peak checks."""

import unittest
from hashlib import sha256
from itertools import permutations

from sympy import Matrix

from composition.fiftyseven._traces import ideals, least
from composition.fiftyseven.allreturns import source8
from composition.fiftyseven.coexist import optim
from composition.fiftyseven.jointpeak import best
from composition.fiftysix import itinerary as it
from composition.fiftysix.rebase import evaluate
from composition.fortyseven.common import past
from test_composition57_closing import manual


class TestReturnsAtTwoDates(unittest.TestCase):
    def test_collection(self):
        full = past(57, "allreturns")
        n, lines = source8()
        d = full["sixteen"]
        self.assertEqual(full["collection"]["roots"], 4268873)
        self.assertEqual(n, 3000000001)
        self.assertEqual(sha256(lines.encode()).hexdigest(), d["ordered_roots"])
        roots = lines.splitlines()
        self.assertEqual(len(roots), 51432)
        for word in roots[::10037] + [roots[-1]]:
            peak, H = manual(8, list(map(int, word.split()[1:])))
            self.assertLessEqual(peak, 21)
            self.assertEqual(Matrix(H).rank(), 30)
        self.assertEqual((d["traces"], d["orders"]), (1427940, 95582872023940))
        self.assertEqual(sum(r[2] for r in d["peak_binary"]), d["orders"])
        self.assertEqual(full["control"]["orders"], 265728)

    def test_three(self):
        cases = past(57, "coexist")
        self.assertEqual([x["simultaneous"] for x in cases["cases"]], [True, False])
        for x in cases["cases"]:
            full = set(x["splits"])
            w = x["trace"]
            data = it.setup(8)[3]
            masks = [t[2] for t in it.walk(8, data, w)]
            for s, p in ideals(8, w):
                if not s:
                    continue
                A = [
                    data[sum(1 << j for j, k in enumerate(p) if mask >> k & 1)]
                    for mask in masks
                ]
                q = {a for a in A if any(a)}
                r = len(q) >= 30 and Matrix(list(q)).rank() == 30
                self.assertEqual(r, s in full)
            for rec in x["plans"]:
                path = rec["word"]
                self.assertEqual(least(8, w), least(8, path))
                self.assertEqual(rec["price"], max(r[0] for r in rec["readings"]))
                for t, reading in zip(rec["dates"], rec["readings"], strict=True):
                    self.assertEqual(
                        list(evaluate(8, path[t:] + path[:t], data)), reading
                    )
        self.assertEqual(
            [r[-1] for r in cases["cases"][0]["plans"][-1]["readings"]], [14, 8, 1]
        )
        for a in cases["both"]:
            fee, H = manual(8, a["word"])
            self.assertEqual(fee, 14)
            self.assertEqual(
                abs(Matrix([H[j] for j in a["dates"]]).det(method="domain-ge")), 1
            )

    def test_samples(self):
        d = past(57, "jointpeak")
        self.assertEqual(d["delay"], [[1, 1, 363], [2, 2, 1]])
        self.assertEqual(sum(n for _, _, b, n in d["indices"] if b == 1), 11)
        self.assertEqual(d["rational"]["peak"], 15)
        self.assertEqual(d["integral"]["peak"], 16)
        for split, *w in past(57, "allreturns")["sixteen"]["options"][::29]:
            self.assertEqual(optim(8, w, [split])[0], best(8, w, split)[0])

    def test_small(self):
        w = [0, 2, 1, 1, 2, 0]
        # Compare with all interleavings on an actual, tiny route.
        root = least(4, w)
        for mask, p in ideals(4, root):
            if not mask:
                continue
            t = mask.bit_count()
            first = [x for i, x in enumerate(root) if mask >> i & 1]
            second = [x for i, x in enumerate(root) if not mask >> i & 1]
            scores = []

            def peak(u):
                order = list(range(8))
                h = 0
                for a in u:
                    order[a], order[a + 1] = order[a + 1], order[a]
                    h = max(
                        h,
                        sum(x > y for j, x in enumerate(order) for y in order[j + 1 :]),
                    )
                return h

            for path in set(permutations(w)):
                if least(4, path[:t]) != least(4, first) or least(4, path[t:]) != least(
                    4, second
                ):
                    continue
                scores.append(max(peak(path), peak(path[t:] + path[:t])))
            self.assertEqual(best(4, root, mask)[0], min(scores))
