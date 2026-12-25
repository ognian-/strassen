"""Loaded stages, minimal obstructions, physical survival and prices."""

from itertools import product
from unittest import TestCase

from composition.fiftyfour import lanefees, lanenames, pressure, stagger
from composition.fiftyfour.common import past
from composition.fiftythree.relays import series


class TestLanes(TestCase):
    def test_supply(self):
        for F in [
            [(0, 3), (2, 5)],
            [(0, 1), (0, 3), (3, 5), (1, 4)],
            [(0, 5), (0, 2), (4, 5)],
        ]:
            for a in range(3):
                possible = [
                    pressure.loads([I for i, I in enumerate(F) if S >> i & 1], 5)
                    for S in range(1 << len(F))
                ]
                for z in product(range(a + 1), repeat=5):
                    self.assertEqual(
                        pressure.passes(tuple(F), a, z),
                        any(
                            all(x <= y <= a for x, y in zip(z, row)) for row in possible
                        ),
                    )

    def test_shortest(self):
        for mix in ((1, 1, 1), (2, 0, 1), (0, 1, 3), (2, 2, 2)):
            X = stagger.shortest(*mix)
            self.assertEqual(len(X), sum(mix) + 2)
            self.assertIsNotNone(stagger.obstructions(X, *mix))
            stagger.check(X, *mix)
            stagger.check(stagger.ladder(*mix, 10), *mix)
        self.assertIs(pressure.split(series("ABABA", 3), 1, 1, 1)[0], False)

    def test_whole(self):
        P = past(54, "laneprices")
        self.assertEqual(
            [
                len(P["all"]),
                sum(z[3][0] >= 0 for z in P["all"]),
                sum(z[4][0] >= 0 for z in P["all"]),
            ],
            [580, 343, 524],
        )
        U = past(54, "repairs")["runs"]
        self.assertEqual(len(U), 141)
        self.assertEqual(sum(sum(n for _, n in z[-2]) for z in U), 108736)
        self.assertEqual(max(z[-1][0] for z in U), 14)

    def test_literal_arms(self):
        self.assertEqual(lanenames.burst(), [[1, 2], [0, 0], [1, 2]])
        self.assertEqual(sum(v for _, v in past(54, "lanenames")["literal"]), 752)
        for h, mode, mix, _, arm, diff, hist, witness in past(54, "repairs")["runs"]:
            self.assertEqual(sum(v for _, v in arm), 64 * mix[2])
            self.assertEqual(sum(v for _, v in arm), sum(v for _, v in diff))
            self.assertEqual(sum(v for _, v in hist), 32 * (2 * sum(mix) + mix[2]))
            if len(witness) > 1:
                self.assertEqual(sum(x for x, _ in witness[-1]), witness[0])
                if not mode:
                    self.assertTrue(all(not x for x, _ in witness[-1][1:]))

    def test_ties(self):
        Q = past(54, "lanefees")
        U = [tuple(x) for x, _ in Q[5][1]]
        self.assertIsNone(lanefees.region((15, 6, 11), U))
        self.assertEqual(lanefees.region((16, 7, 4), U), [[["1/3", "1"]], []])
        self.assertEqual([q[0] for q in lanefees.price(U, 0)], ["0", "1/7", "1/6"])
