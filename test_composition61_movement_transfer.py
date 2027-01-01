"""Check the installed alphabet certificates and local four-letter languages."""

from itertools import pairwise, permutations
from unittest import TestCase

from composition.sixtyone import movement_transfer as m


def direct(degrees, payments, data):
    a, b, w = data
    d = set(payments)
    held = set(w) | d
    unused = d - {i + j for row in (a, b) for i, j in pairwise(row)}
    starts = {}
    ends, inside = (
        {i for i, j in enumerate(degrees, 1) if j == kind} - set(a + b)
        for kind in (1, 2)
    )
    for e in ends:
        for x, y in permutations(inside, 2):
            if e + x not in unused or x + y not in unused or e + x + y in held:
                continue
            starts[e, x, y] = sum(
                1 << z
                for z in inside - {x, y}
                if y + z in unused - {e + x, x + y}
                and {x + y + z, e + x + y + z}.isdisjoint(held)
            )
    return starts


class Transfer(TestCase):
    def test_explicit(self):
        rows = m.read("movement_transfer", 61)
        old = [m.read(f"movement_bids{k}", 60) for k in range(3)]
        palettes = list(m.palettes(3))
        classes, switch = rows["installation"]["first"]
        lights = set(map(tuple, switch))
        for idx in (0, 5, 20, 41, 60):
            i, q = rows["starts"]["labels"][idx]
            data = next(r[-1][q][0] for r in old[i // 3] if r[:3] == [i, 4, 4])
            a, b = [direct(*palettes[i], row) for row in data]
            self.assertEqual(a.keys(), b.keys())
            self.assertEqual([a, b], [m.residuals(*palettes[i], row) for row in data])
            h = m.difference(*[[z.bit_count() for z in d.values()] for d in (a, b)])
            self.assertEqual(h, dict(rows["starts"]["deltas"][idx]))
            hits = sum(
                (classes[e - 7], z) in lights
                for (e, x, y), mask in a.items()
                for z in m.unpack(mask ^ b[e, x, y])
            )
            self.assertEqual(hits % 2, 1)

    def test_cost(self):
        raw = m.read("movement_transfer", 61)
        rows = [dict(h) for h in raw["starts"]["deltas"]]
        self.assertEqual(len(rows), 61)
        self.assertEqual(len(raw["starts"]["direct"]), 8)
        self.assertEqual(raw["starts"]["affine"], [17, 13])
        self.assertFalse(any(m.equal(h, raw["six"], 6) for h in rows))
        self.assertTrue(all(x % 2 == 0 for x in rows[41].values()))
        self.assertEqual([m.additive(rows, k) for k in range(3, 6)], [0, 0, 0])
        self.assertEqual(raw["installation"]["good"], [0, 0, 85, 230, 120, 20, 1])
        pairs = raw["omissions"]["pairs"]
        self.assertEqual(len(pairs), 160)
        hists = [m.difference(m.paircounts(*x), m.paircounts(*y)) for x, y in pairs]
        self.assertEqual(m.cubic(hists)["mod4"], raw["omissions"]["mod4"])
        self.assertEqual(raw["omissions"]["cubic"], [37, 37])
