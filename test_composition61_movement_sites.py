"""Reconstruct the positions without identifying any pair at the receiver."""

import itertools
from unittest import TestCase

from composition.fiftyseven.rightsets import read
from composition.sixtyone import movement_anchor as a
from composition.sixtyone import movement_sites as s


class Marks(TestCase):
    def test_positions(self):
        board = read("movement_sites", 61)
        for mode, _, _, _, _, rows, result in board["first"] + board["probes"]:
            expected = s.decode(s.inverse(mode, rows))
            self.assertEqual(list(expected), result)
            if mode == "two":
                for permuted in itertools.product((0, 1), repeat=len(rows)):
                    raw = [
                        (d, x, y) if flag else (d, y, x)
                        for (d, x, y), flag in zip(rows, permuted, strict=True)
                    ]
                    self.assertEqual(s.decode(s.inverse(mode, raw)), expected)
        self.assertEqual(
            [x[:2] for x in board["probes"]], [["two", 2], ["component", 3]]
        )

    def test_anchor(self):
        board = read("movement_anchor", 61)
        for h, record in zip((1, 2, 7), board["probes"], strict=True):
            jobs, expected, starts = record
            self.assertEqual(len(jobs), h + 4)
            self.assertEqual(len(starts), 2)
            for _, _, m, raw, delta in starts:
                self.assertEqual(m, h + 2)
                self.assertEqual(delta, [[4, h + 1, h]])
                recovered, edits = a.anchored(raw, m)
                self.assertEqual(edits, delta)
                self.assertEqual(list(s.decode(recovered)), expected)

    def test_uniform(self):
        for sizes in [
            (1, 1, 1, 1),
            (1, 3, 7),
            (1, 2, 2, 4, 4),
            (1, 1, 2, 3, 23),
            (2, 2, 2),
            (4, 7, 9, 10),
        ]:
            n = sum(sizes)
            degrees = []
            truth = []
            for j, w in enumerate(sizes):
                remaining = [x for i, x in enumerate(sizes) if i != j]
                d = sum(a * b for a, b in itertools.combinations(remaining, 2))
                truth.extend([(d, n - w)] * w)
                degrees.extend([d] * w)
            self.assertEqual(a.uniform(degrees), sorted(truth))
