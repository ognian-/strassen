"""Independent checks for one calibration and an extra loss."""

import json
import unittest
from math import gcd
from pathlib import Path

import numpy as np

from composition.sixty import joint, middle

ARCHIVE = Path(__file__).parent / "artifacts" / "campaign60"


class Joint(unittest.TestCase):
    def test_signed_repairs(self):
        record = json.loads((ARCHIVE / "joint.json").read_text())
        states = list(map(set, joint.STATES))
        for name in ("first", "advanced"):
            data = record[name]
            roles = data["signed"].split()
            marks = np.array([1 if word[0] == "+" else -1 for word in roles] + [-1, 1])
            rows = []
            for word in roles:
                _, a, b, c, d = word
                rows.append([int(a in s and (b in s or {c, d} <= s)) for s in states])
            for t in (states[0], states[-1]):
                rows.append([[1, 1, 2, 4, 8][len(s & t)] for s in states])
            mat = np.array(rows)
            self.assertTrue(np.all(marks @ mat == 0))
            v = np.array(data["relation"])
            self.assertEqual(gcd(*v), 1)
            self.assertTrue(np.all(v @ mat == 0))
            self.assertEqual(v[-2], -data["det"])
            self.assertEqual(
                data["hidden_order_index"],
                abs(2 * v[:-2] - data["det"] * marks[:-2]).tolist(),
            )
            self.assertGreater(min(data["hidden_order_index"]), 1)
            self.assertEqual(data["worst"], list(map(max, zip(*data["prices"]))))
            self.assertEqual(len(data["prices"]), 72)
        self.assertGreater(
            record["first"]["worst"][0], 700 * record["advanced"]["worst"][0]
        )

    def test_pilot(self):
        data = json.loads((ARCHIVE / "joint.json").read_text())
        b = data["base"]
        self.assertEqual(sum(b["pair_defects"].values()), 2415)
        self.assertEqual(sum(b["triples"].values()), 54740)
        self.assertEqual(min(map(int, b["pair_defects"])), 8)
        self.assertEqual(min(map(int, b["triples"])), 1)
        self.assertEqual(len(b["extra_role"]), 17)
        self.assertEqual(b["swaps"]["best"], 7)
        self.assertEqual(b["swaps"]["tried"], 854)
        self.assertEqual(min(b["hidden_type_mass"]), 38)
        self.assertEqual(b["total_silent"], ["5012"])
        self.assertEqual(b["replacement_dets"][2], 0)
        self.assertEqual(b["early1_late1"], {"70": 69, "68": 1})

    def test_middle_certificates(self):
        data = json.loads((ARCHIVE / "middle.json").read_text())
        for p, key in [(3, "six"), (4, "eight")]:
            _, C = middle.panel(p)
            chosen = data[key]["panel"]
            covered = set()
            for b, pairs, height in data[key]["bases"]:
                x = middle.recover(C, [chosen[i] for i in b])
                self.assertEqual(np.abs(x).max(), height)
                for i, j in pairs:
                    self.assertFalse(set(b) & {i, j})
                    covered.add((i, j))
            n = len(chosen)
            self.assertEqual(len(covered), n * (n - 1) // 2)
            self.assertGreaterEqual(2 ** (n - C.shape[1]) - 1, n)
            self.assertLess(2 ** (n - 1 - C.shape[1]) - 1, n - 1)
        self.assertEqual(len(set(data["pentagon"]["repair"])), 6)
