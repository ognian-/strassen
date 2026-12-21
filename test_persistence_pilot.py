"""Independent checks for the trajectory and simultaneous-witness comparison."""

import json
import unittest
from itertools import combinations, product

from composition import persistence_pilot as ph


def brute(edges):
    """Enumerate all chains, independent of the pilot's spanning forest."""
    cycles = set()
    for k in range(len(edges) + 1):
        for chain in combinations(edges, k):
            if all(sum(v in e for e in chain) % 2 == 0 for v in range(4)):
                cycles.add(frozenset(chain))
    boundaries = {frozenset()}
    for face in combinations(range(4), 3):
        triangle = frozenset(combinations(face, 2))
        if triangle <= edges:
            boundaries |= {b ^ triangle for b in boundaries}
    return cycles, boundaries


class PersistencePilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = ph.run()

    def test_artifact(self):
        self.assertEqual(self.report, json.loads(ph.OUTPUT.read_text()))

    def test_inclusions(self):
        # All 729 nested pairs of labelled four-vertex graphs.
        pairs = list(combinations(range(4), 2))
        for mask in product(range(3), repeat=len(pairs)):
            a = {e for e, v in zip(pairs, mask, strict=True) if v == 2}
            b = {e for e, v in zip(pairs, mask, strict=True) if v}
            u, v, image = ph.homology(4, a, b)
            z, d = brute(a)
            y, f = brute(b)
            for edges, betti, cycles, bounds in ((a, u, z, d), (b, v, y, f)):
                self.assertEqual(2 ** betti[1] * len(bounds), len(cycles))
                self.assertEqual(2 ** betti[0] * 2 ** len(edges), 16 * len(cycles))
            self.assertEqual(2**image * len(z & f), len(z))

    def test_odd_clock(self):
        curves = self.report["curves"]
        self.assertEqual(len(curves), 12)
        self.assertEqual(self.report["replies"], 1219120)
        for curve in curves:
            ranks = curve["beta0"]
            self.assertEqual(ranks, sorted(ranks, reverse=True))
            self.assertEqual(ranks[-1], 1)
            for t, raw in curve["ordinary_mismatches"]:
                self.assertLess(raw, ranks[t])
        large = next(r for r in curves if (r["k"], r["t"]) == (11, 17))
        self.assertEqual(large["beta0"][:9], [82] * 6 + [81] * 3)
        self.assertEqual(large["ordinary_mismatches"][0], [5, 81])
        self.assertEqual(large["beta0"][34], 53)

    def test_isometric_endpoints(self):
        a, b = self.report["matched"]["examples"]
        self.assertEqual(a["ranks"], [[1, 1], [1, 1], 0])
        self.assertEqual(b["ranks"], [[1, 1], [1, 1], 1])
        self.assertEqual([a["first_merge"], b["first_merge"]], [49, 51])
        # Five trajectories in each set, each endpoint characterized at all scales.
        for ex in (a, b):
            for depth, t in zip(ex["trit_depths"], (8, 17), strict=True):
                paths = []
                for x in ex["suffix_starts"]:
                    states = []
                    while len(states) <= t:
                        y = 3 * x + 1
                        states.extend([x] * ((y & -y).bit_length()))
                        x = y // (y & -y)
                    paths.append(states)
                for r in range(max(depth) + 2):
                    self.assertEqual(
                        ph.contact(list(zip(*paths)), 0, t, 3**r),
                        {
                            e
                            for e, d in zip(
                                combinations(range(5), 2), depth, strict=True
                            )
                            if d >= r
                        },
                    )

    def test_simultaneity(self):
        # Three different pair meetings, then a common witness.
        frames = [[0, 0, 1], [0, 1, 0], [1, 0, 0], [0, 0, 0]]
        self.assertEqual(ph.simultaneous(frames, 1, 2, 2)["lost"], 0)
        early = ph.simultaneous(frames, 2, 2, 3)
        self.assertEqual((early["lost"], early["still_lost"]), (1, 0))
        data = self.report["observations"]["81"]
        self.assertEqual(
            (data["early"], data["longer"], data["forward"]), ([5, 27], [1, 14], 4)
        )
        joint = data["joint"]
        self.assertEqual((joint["lost"], joint["still_lost"]), (28, 27))
        self.assertEqual(joint["flag_rank"], data["edges"][0] - 82 + 5 - 27)
        self.assertEqual(
            self.report["angles"],
            {"29": [[0, 1, 17], [2, 1, 2]], "30": [[0, 1, 47], [1, 1, 15], [2, 1, 11]]},
        )


if __name__ == "__main__":
    unittest.main()
