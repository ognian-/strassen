"""Independent checks for late swaps at the observer and at its inputs."""

import json
import unittest
from itertools import combinations_with_replacement

from composition.sixty.observer import (
    ROOT,
    actual,
    damage,
    radius,
    routes,
)


class ObserverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "artifacts/campaign60/observer.json").read_text())

    def test_radius(self):
        for n in range(1, 7):
            clouds = [
                {(j, z & ~(1 << j)) for z in radius(x, n) for j in range(n)}
                for x in range(1 << n)
            ]
            for a, b in combinations_with_replacement(range(len(clouds)), 2):
                self.assertEqual(bool(clouds[a] & clouds[b]), damage(a, b))

    def test_route(self):
        table = routes()
        self.assertEqual(json.loads(json.dumps(table)), self.data["routes"])
        self.assertEqual(len(table["rows"]), 58)
        self.assertEqual(table["received"], 29809)

    def test_merge(self):
        table = actual()
        self.assertEqual(json.loads(json.dumps(table)), self.data["merges"])
        self.assertEqual(len(table["full"]["blind"]), 35)
        self.assertIsNone(table["full"]["late"])
        self.assertEqual(table["full"]["early"]["choices"], 1)
        self.assertEqual(table["full"]["clean"]["number"], 4)
        self.assertEqual(table["hidden_slots"]["collisions"], 72)
        self.assertEqual(table["raw"]["price"], 12)
        self.assertEqual(len(table["raw"]["solutions"]), 10)
