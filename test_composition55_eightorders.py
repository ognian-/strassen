"""Independent determinant checks and physical gate replay."""

import json
import unittest
from math import gcd
from pathlib import Path

import numpy as np
from sympy import Matrix

from composition.fiftyfive import _oddminor as om
from composition.fiftyfive import diagonalorders as spatial
from composition.fiftyfive.eightorders import schedule
from composition.fiftyfour import _addresses as ad

DATA = Path(__file__).with_name("artifacts") / "campaign55"


class MinorCheck(unittest.TestCase):
    def test_exact_lift_and_all_replacements(self):
        for n in (3, 15, 33):
            M = 3 * np.eye(n, dtype=int) - np.diag(np.ones(n - 1, dtype=int), k=1)
            M[-1, 0] = 2
            q = np.eye(n, dtype=int)
            d, e = abs(int(Matrix(M).det())), Matrix(M).inv() * Matrix(M).det()
            cert = om.certificate(M, q)
            self.assertEqual(cert["det_abs"], d)
            self.assertEqual(cert["other_abs"], abs(e[cert["added"], cert["replaced"]]))
            R = om.adjugate_residues(M, d)
            self.assertEqual(R.tolist(), (e % (1 << 40)).tolist())
            self.assertEqual(
                om.candidates(M, q, d),
                [[i, j] for i in range(n) for j in range(n) if abs(e[i, j]) == 1],
            )

    def test_frozen_and_open(self):
        for name, case in json.loads((DATA / "eightorders.json").read_text()).items():
            order = list(range(16))
            starts = set()

            def capture(order=order, starts=starts):
                circle = order * 2
                for j in range(8):
                    s = sum(1 << k for k in circle[j : j + 8])
                    starts.add(min(s, 65535 ^ s))

            capture()
            word = schedule(name)
            for batch in word.split("."):
                for letter in batch:
                    i = int(letter, 16)
                    order[i : i + 2] = order[i : i + 2][::-1]
                capture()
                if name == "frozen":
                    self.assertEqual(sorted(order[:8]), list(range(8)))
            self.assertEqual(len(starts), 1430)
            i = int(case["final_move"], 16)
            order[i : i + 2] = order[i : i + 2][::-1]
            capture()
            self.assertEqual(len(starts), 1431)
            self.assertFalse(case["one_exchange_candidates"])
            self.assertEqual(
                gcd(case["minors"]["det_abs"], case["minors"]["other_abs"]), 1
            )

    def test_pilot_minors_agree(self):
        data = json.loads((DATA / "diagonalorders.json").read_text())
        pilot = json.loads(
            (DATA.parent / "campaign55_pilot/diagonals.json").read_text()
        )
        for p in (6, 7):
            cert = data[str(p)]["diagonal_certificate"]
            self.assertEqual(
                cert["det_abs"], abs(pilot["histograms"][p - 1]["minors"][0][-1])
            )
            self.assertFalse(data[str(p)]["one_exchange_candidates"])
        self.assertEqual(data["8"]["open_route"]["integral"], 436)
        self.assertEqual(data["8"]["plus_twice"]["rational"], 434)
        self.assertEqual(ad.cuts(8)[1], 327)

    def test_exact_survivors(self):
        data = json.loads((DATA / "diagonalorders.json").read_text())["8"]
        _, H, m = ad.panel(8)
        starts = spatial.dl.representatives(8)
        for raw, expected in [(False, [6, 6]), (True, [9, 12])]:
            key = "raw_division" if raw else "division"
            survivors = m[data[key]["single_mask_binary_survivors"]]
            bins = list(spatial.measured(8, starts, H, m, raw))
            physical = {r.tobytes() for _, a in bins[:2] for r in np.vstack([a, -a])}
            for t in survivors:
                self.assertIn(H[t].tobytes(), physical)
            for name, count in zip(["open", "frozen"], expected, strict=True):
                _, W = ad.route(8, schedule(name))
                self.assertEqual(sum(min(t, 65535 ^ t) in survivors for t in W), count)
