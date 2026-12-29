from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from unittest import TestCase

from composition.fiftyseven._singlecell import sign
from composition.fiftyseven._triplecell import triple
from composition.fiftyseven.jointside import more
from composition.fiftyseven.readbackpairs import check
from composition.fortyseven.common import past


class LastScalar(TestCase):
    def test_extensions(self):
        r = past(57, "triples")
        self.assertEqual(
            [k for k, u in enumerate(r["start"]) if u["next"]], [15, 17, 22]
        )
        self.assertEqual(r["lifts"], 6144)
        self.assertEqual(r["extensions"], [{"compatible": 0, "surviving": []}])
        A = tuple(map(tuple, r["start"][22]["pairs"]))
        self.assertEqual(triple(A, (6, 10, 12)), ([], [(Q(5, 3), Q(-1, 3))]))
        s = past(57, "fivecross")
        self.assertEqual([v[1] for v in s["types"]], [3, 3, 2, 2, 0])
        self.assertEqual(s["four"], [])

    def test_two_columns(self):
        r = past(57, "freecells")
        ids = [i for i, a in enumerate(r) if a["two"]]
        self.assertEqual(ids, [11, 38])
        disjoint = [
            (i, j)
            for (i, *_), (j, *_) in combinations(r[11]["next"], 2)
            if set(i).isdisjoint(j)
        ]
        self.assertGreater(len(disjoint), 1)
        self.assertEqual(len(r[11]["two"]), 1)
        self.assertIn(tuple(r[11]["two"][0][:2]), disjoint)
        W = r[38]
        edges = defaultdict(set)
        for (i, j), [curve], points in W["next"]:
            self.assertFalse(points)
            edges[curve].add((i, j))
        self.assertEqual(len(edges), 2)
        for X, Y, [f], pts in W["two"]:
            self.assertFalse(pts)
            self.assertTrue(tuple(X) in edges[f] and tuple(Y) in edges[f])
        for F in edges.values():
            self.assertEqual(len({(i & 13, j & 13) for i, j in F}), 3)
        for y in range(4, 16):
            vals = [
                (sign(a, y) - 1, sign(b, y) - sign(1, y)) for a, b in [(4, 9), (12, 5)]
            ]
            self.assertTrue(any((x == 0) != (z == 0) for x, z in vals))

    def test_all_remaining(self):
        last = past(57, "lastaxis")
        self.assertEqual(len(last), 141)
        self.assertEqual(
            [i for i, r in enumerate(last) if r["generic"] or r["points"]],
            [0, 2, 3, 4, 5, 7, 8],
        )
        P = past(57, "readbackpairs")
        self.assertEqual(sum(len(r["generic"]) for r in P), 4)
        self.assertEqual(len(P[2]["points"]), 4)
        self.assertTrue(
            all(not r["generic"] and not r["points"] for r in past(57, "jointside"))
        )
        for t in (Q(1, 2), Q(1, 3), Q(-1, 3), Q(-3), Q(3)):
            self.assertEqual(len(check(P[2]["A"], t, bool)), 4)
            self.assertFalse(check(P[2]["A"], t, bool, more))
