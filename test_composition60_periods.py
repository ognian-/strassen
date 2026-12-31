"""Independent checks on the losses, period lattices and marked motion of LX."""

import json
import unittest
from itertools import product
from pathlib import Path

import numpy as np
from sympy import Matrix

from composition.sixty import gates, moving, periods, receiver

HERE = Path(__file__).parent / "artifacts" / "campaign60"


def archive(name):
    return json.loads((HERE / f"{name}.json").read_text())


class Periods(unittest.TestCase):
    def test_fillings(self):
        data = archive("periods")
        self.assertEqual({abs(Matrix(A).det()) for A in data["link"]["pairing"]}, {1})
        gate, characters = periods.signals()
        Q = np.array(data["link"]["Q"])
        self.assertTrue(np.array_equal(gate @ Q, np.eye(17, dtype=int)))
        self.assertEqual(abs(Matrix(gate @ characters).det()), 2**20)
        R = np.array(data["reflection"])
        self.assertEqual(int(R[6:, 6:].trace()), -7)
        self.assertTrue(np.array_equal(R @ R, np.eye(17, dtype=int)))

    def test_directed(self):
        answer = periods.directed()
        self.assertEqual(answer["pair"][3], [(1, 287), (15, 15)])
        self.assertEqual(answer["pair"][4], [(1, 113), (1, 49)])
        self.assertTrue(all(left == right for left, right in answer["pair"][:3]))

    def test_faults(self):
        # Exclude an edge in turn and recompute shortest paths by relaxation.
        def distance(w):
            best = 10**4
            for k, (a, b) in enumerate(gates.EDGES):
                d = [10**4] * 16
                d[a] = 0
                for _ in range(15):
                    for j, (u, v) in enumerate(gates.EDGES):
                        if j != k:
                            d[u] = min(d[u], d[v] + w[j])
                            d[v] = min(d[v], d[u] + w[j])
                best = min(best, d[b] + w[k])
            return best

        data = archive("gates")
        for key in ["symmetric", "free"]:
            for needed, w in enumerate(data[key], 2):
                self.assertEqual(distance(w), needed)
        self.assertEqual([sum(w) for w in data["symmetric"]], [20, 27, 32, 42, 48, 58])

    def test_root_readings(self):
        x = np.array(list(product(range(3), repeat=5)))
        for row in archive("frames")["contractions"]:
            readings = (x @ np.array(row["residue"]).T) % 3
            self.assertFalse((readings.sum(axis=1) % 3).any())
            for i in range(6):
                self.assertEqual(
                    len(set(map(tuple, np.delete(readings, i, axis=1)))), 243
                )
            self.assertEqual(
                len(set(map(tuple, (readings - readings[:, 0, None]) % 3))), 81
            )


class Motion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.states = receiver.STATES
        cls.a = np.array(moving.decisions(cls.states))
        cls.b = np.array(moving.tilt(cls.states))

    def test_two_levels(self):
        i = [k for k, h in enumerate(self.states) if max(h[:5]) < 2]
        s = np.array([(-1) ** sum(self.states[k][:5]) for k in i])
        self.assertEqual((self.a[i] @ s, self.b[i] @ s), (2, -1))
        for skip in range(5):
            for word in product(range(2), repeat=4):
                self.assertEqual(
                    sum(
                        r
                        for k, r in zip(i, s, strict=True)
                        if self.states[k][:skip] + self.states[k][skip + 1 : 5] == word
                    ),
                    0,
                )

    def test_flux_quotient(self):
        # Group by visible coordinates and sum all three lifts directly.
        q = np.array([moving.coordinates(x) for x in self.states])
        self.assertEqual((self.a @ q[:, 0] % 9, self.b @ q[:, 0] % 9), (2, 8))
        for i, j in receiver.PAIRS:
            residue = {}
            for x, v in zip(self.states, q, strict=True):
                key = tuple(x[k] for k in range(6) if k not in (i, j))
                residue[key] = residue.get(key, 0) + v
            self.assertFalse(
                (np.array(list(residue.values())) % [9, 3, 3, 3, 3, 3]).any()
            )

    def test_repeated_shift(self):
        self.assertEqual(
            moving.lost(self.states, self.a, self.b), [[43, 33], [44, 34], [44, 34]]
        )
        table = archive("moving")["channels"]
        self.assertEqual(
            [table[k]["ternary_rank"] for k in ["original", "tilted", "contrast"]],
            [243, 243, 126],
        )

    def test_changing_panels(self):
        f = self.a - self.b
        for m, cost in [(2935, 3), (17401, 9)]:
            prices = []
            for j in range(15):
                if (m >> j) & 1:
                    mask = m ^ (1 << j)
                    self.assertTrue(all(w & mask for w in receiver.restrictions(f)))
                    prices.append(receiver.panel_price(mask, f))
            self.assertEqual(max(prices), cost)
        self.assertEqual(
            archive("receiver")["all_prices"], {"0": 22973, "3": 9467, "9": 328}
        )
