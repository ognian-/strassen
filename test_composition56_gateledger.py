import json
from pathlib import Path
from unittest import TestCase

from composition.fiftysix import gateledger as g


class Gates(TestCase):
    def test_fresh(self):
        data = json.loads(Path("artifacts/campaign56/gateledger.json").read_text())[
            "fresh"
        ]
        self.assertEqual(data["prefixes"], [[[], 4853], [[2], 30], [[4], 30]])
        f = data["failure"]
        self.assertEqual(f["pair"], [1, 10])
        self.assertEqual([x[1] + x[4] for x in f["left"]], [0, -1, 0])
        self.assertEqual([x[1] + x[4] for x in f["right"]], [0, 0, 0])
        self.assertEqual(
            g.lattice([f["left"][j] for j in [0, 2]]),
            g.lattice([f["right"][j] for j in [0, 2]]),
        )

    def test_square(self):
        rows = g.setup(5)[3]
        a, p = g.trace(5, rows.__getitem__, [0, 1, 6])
        b, q = g.trace(5, rows.__getitem__, [0, 6, 1])
        self.assertEqual(p, q)
        self.assertNotEqual(g.lattice(a), g.lattice(b))
        self.assertEqual(g.lattice(a[::2]), g.lattice(b[::2]))

    def test_shifts(self):
        for case in json.loads(
            Path("artifacts/campaign56/gateledger.json").read_text()
        )["archive"]:
            r = case["shift_ranks"]
            self.assertGreater(r[0], max(r[1:]))
