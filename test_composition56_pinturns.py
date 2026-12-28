"""Carry from successive physical additions on each of the 18 paths."""

import json
from itertools import permutations
from pathlib import Path
from unittest import TestCase

BASE = Path(__file__).parent / "artifacts/campaign56"


class TestPins(TestCase):
    def test_orders(self):
        R = json.loads((BASE / "pinturns.json").read_text())
        Z = json.loads((BASE / "eighteenpins.json").read_text())["classification"][
            "hits"
        ]
        for route in R["routes"]:
            best = None
            for p in permutations(range(6)):
                V = []
                for A, B in zip(R["classes"], Z, strict=True):
                    value = 0
                    for y, z, W in zip(
                        A["rows"], B["weights"], A["winding"], strict=True
                    ):
                        x = route["start"]
                        k = 0
                        for j, i in enumerate(p):
                            q, x = divmod(x + y[i], 7)
                            k += q
                            if j == 2:
                                value += z * k
                        q, x = divmod(x + 7 - B["offset"], 7)
                        self.assertEqual((q + k, x), (W, route["start"]))
                    V.append(value % 7)
                if all(V):
                    pending = list(range(6))
                    hops = 0
                    for i in p:
                        hops += pending.index(i)
                        pending.remove(i)
                    key = [hops, list(p), V]
                    best = key if best is None else min(best, key)
            self.assertEqual(route["best"], best)
