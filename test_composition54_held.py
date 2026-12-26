"""Independent check of reverse pricing and address-dependent writes."""

import json
from pathlib import Path
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.heldwrites import verify
from composition.fiftyfour.tripleslots import expand, graph, stock


class Deliveries(TestCase):
    def setUp(self):
        rows = json.loads(
            (
                Path(__file__).parent
                / "composition"
                / "fiftyfour"
                / "_hold_orders.json"
            ).read_text()
        )
        self.entries = {(p, h): (events, pi) for p, h, events, pi in rows}

    def test_reverse(self):
        # Record the live output sets by first and last occurrence and
        # reconstruct the rent from marked addresses alone.
        sides, edges = graph(1)
        for (p, h), (events, pi) in self.entries.items():
            index = dict(events)
            slots = expand(stock(sides, edges, p), 8, set(index.values()), edges)
            ref = sorted(x for x in slots for _ in slots[x])
            word = [ref[j] for j in pi]
            ready = [0] * (len(word) + 1)
            for bit in range(96):
                L = [j for j, x in enumerate(word) if x >> bit & 1]
                for i in range(min(L) + 1, max(L) + 1):
                    ready[i] += 1
            first = set()
            last = set()
            for e in set(index.values()):
                l, r = sorted(j for j in index if index[j] == e)
                first.add(l)
                last.add(r)
                for i in range(l + 1, r + 1):
                    ready[i] += 1
            a = max(v + int(j not in last) for j, v in enumerate(ready[:-1]))
            rev = ready[::-1]
            b = max(v + int(len(word) - j not in last) for j, v in enumerate(rev) if j)
            self.assertEqual(a, b)
            self.assertEqual(a, verify(p, h, events, pi)[1])
            self.assertEqual(len(first), h)
            self.assertFalse(first & last)

    def test_both_pieces(self):
        H, pi = self.entries[2, 5]
        wrong = [row[:] for row in H]
        wrong[0][1], wrong[1][1] = wrong[1][1], wrong[0][1]
        with self.assertRaises(AssertionError):
            verify(2, 5, wrong, pi)
        v = verify(2, 5, H, pi)
        self.assertEqual(v[:3], [11, 10, 4])
        self.assertEqual([j for j, h, r, e in v[3] if h + r == 10], [131, 154])

    def test_strictness(self):
        R = past(54, "heldwrites")["results"]
        for p, row in enumerate(R):
            ok = {
                (mode, h): word is not None for mode, h, b, n, word in row["necessity"]
            }
            self.assertEqual((ok["forward", 1], ok["reverse", 1]), (True, False))
            self.assertEqual((ok["forward", 5], ok["reverse", 5]), (p == 2, p != 1))
            self.assertFalse(ok["fixed", 5])
