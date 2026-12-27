"""Direct determinant, phase and ordered-product checks on the historical schedules."""

import json
from collections import defaultdict
from unittest import TestCase

import mpmath as mp
import numpy as np

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import motionmarks as m
from composition.fiftyfour.tripleprobe import paths
from composition.liv_pilot.flows import observed_winds, point, radius


def archived():
    return json.loads((ARCHIVE / "motionmarks.json").read_text())


def trajectory(i):
    w = tuple(2 * int(t) - 1 for t in f"{i:012b}")
    x = m.switches(w)[2]
    return [complex(a, b) for a, b in m.velocities(x)] + [-48 + 0j]


class Marks(TestCase):
    def test_gap_probes(self):
        for mode, A in archived()["charts"].items():
            for j, row in enumerate(A["gaps"]):
                if mode == "line":
                    self.assertIsNone(row["first"])
                    continue
                compare = []
                for a, b, c in row["first"]:
                    z = dict(paths(a, b, c))[mode]
                    _, (x, y), (X, Y) = z
                    u, v = X - x, Y - y
                    obs = observed_winds(z)
                    wind = (
                        ()
                        if not j
                        else tuple(t for k, t in enumerate(obs, 2) if k != j)
                    )
                    pub = (a, c, radius(point(1 + b - a)), radius(point(1 + c - b)))
                    compare.append(
                        (
                            (pub, x * x + y * y + u * u + v * v, x * u + y * v, wind),
                            x * v - y * u,
                        )
                    )
                (l, d), (r, e) = compare
                self.assertEqual(l, r)
                self.assertEqual(abs(d - e), 1)

    def test_noncommuting(self):
        for i in [0, 1, 73, 242, 391, 1235, 2046, 2049, 3598, 4095]:
            with mp.workdps(55):
                for B in [mp.mpf(2), mp.root(2, 4)]:
                    A = mp.eye(2)
                    for w in trajectory(i)[:-1]:
                        A = mp.matrix([[B, w.real], [0, 1]]) * A
                    d = 2 * (B * B - B)
                    ref = (B**3 + 2 * B + 1) * sum(B ** (4 * j) for j in range(12))
                    value = (A[0, 1] - ref) / d
                    t = 2 if B < 2 else 16
                    self.assertLess(abs(value - int(f"{i:012b}", t)), mp.mpf("1e-35"))

    def test_angular_pairs(self):
        data = archived()["switches"]["angle"]
        with mp.workdps(110):
            z = mp.mpc(1, 4) / mp.mpc(1, -4)
            for k in ("classes_adjacent_gap", "tied_partners_gap"):
                _, D, a, b = data[k]

                def p(i):
                    return abs(sum(w * z**j for j, w in enumerate(trajectory(i)))) ** 2

                self.assertLess(
                    abs(abs(p(a) - p(b)) * 17**48 - int(D)), mp.mpf("1e-35")
                )

    def test_rank_six(self):
        phases = defaultdict(set)
        for i in range(4096):
            j = 4095 - int(f"{i:012b}"[::-1], 2)
            phases[min(i, j)].add(i >> 6)
        self.assertEqual(sum(len(s) for s in phases.values()), 4096)
        self.assertEqual(len(phases), 2080)
        self.assertEqual(
            np.bincount([len(s) for s in phases.values()]).tolist(), [0, 64, 2016]
        )
