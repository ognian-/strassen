import json
import unittest
from pathlib import Path

import numpy as np

from composition.fiftysix.switchdegree import (
    find_schedule,
    ordinary,
    reducible,
    trace,
    values,
)


class TestDegree(unittest.TestCase):
    def test_schedule(self):
        data = json.loads(Path("artifacts/campaign56/switchdegree.json").read_text())
        for k in range(1, 11):
            score = data[str(k)]["best"][0]
            self.assertIsNone(find_schedule(k, score - 1))
            self.assertEqual(ordinary(find_schedule(k, score)), [score, score])

    def test_top(self):
        u = trace(1, 2, 15)
        for k in range(6, 15, 2):
            v = values([2 * u[i - 1] - u[i] for i in range(k, 0, -1)])
            hits = []
            for b in range(k - 1):
                ids = [i for i in range(1 << (k - 1)) if not i >> b & 1]
                raw = int((v[ids] >> (k - 1)).sum() % 2)
                inv = int((np.argsort(v)[ids] >> (k - 1)).sum() % 2)
                self.assertEqual(raw, inv)
                if raw:
                    hits.append(b)
            data = json.loads(
                Path("artifacts/campaign56/switchdegree.json").read_text()
            )
            self.assertEqual(hits, data[str(k)]["omissions"])

    def test_extra_truth_table(self):
        from itertools import combinations

        k = 7
        u = trace(1, 2, k)
        w = [2 * u[i - 1] - u[i] for i in range(k, 0, -1)]
        x = values(w, k + 1)
        for d in (3, 4):
            basis = {}
            for r in range(d + 1):
                for t in combinations(range(k + 1), r):
                    a = sum(1 << j for j in t)
                    mask = sum(1 << i for i, y in enumerate(x) if (y & a) == a)
                    while mask and mask.bit_length() in basis:
                        mask ^= basis[mask.bit_length()]
                    if mask:
                        basis[mask.bit_length()] = mask
            ok = True
            for j in range(k):
                mask = sum(1 << i for i in range(len(x)) if i >> j & 1)
                while mask and mask.bit_length() in basis:
                    mask ^= basis[mask.bit_length()]
                if mask:
                    ok = False
            self.assertEqual(reducible(x, d)[0], ok)
            self.assertEqual(ok, d == 4)
