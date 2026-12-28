"""Check the two route edits without invoking the 25-trillion search."""

import json
import unittest
from itertools import combinations
from math import comb, gcd
from pathlib import Path

import numpy as np

from composition.fiftyfive.eightorders import schedule
from composition.fiftyfour import _addresses as ad
from composition.fiftysix import _twominor as tp


class Windows(unittest.TestCase):
    def test_schedules(self):
        for name, step, first, slots in [
            ("open", "1", 287439563, [(870, 108, 9999, 1)]),
            ("frozen", "b", 256728228, [(639, 145, 13170, 5), (339, 76, 47944, 1)]),
        ]:
            data = json.loads(
                (
                    Path(__file__).parent / f"artifacts/campaign56/{name}pairs.json"
                ).read_text()
            )
            word = schedule(name)
            old = []
            extended = []
            for text, dest in [(word, old), (word + step, extended)]:
                o = list(range(16))
                for i, s in enumerate(["", *text.split(".")]):
                    for t in s:
                        k = int(t, 16)
                        self.assertFalse(name == "frozen" and k == 7)
                        o[k], o[k + 1] = o[k + 1], o[k]
                    rows = sorted(int(t, 16) % 8 for t in s) if i else range(8)
                    for j in rows:
                        dest.append((i, sum(2**p for p in o[j + 1 : j + 9])))
            self.assertEqual(len({min(k, 65535 - k) for _, k in old}), 1430)
            self.assertEqual(
                sorted(extended), sorted([*old, (old[-1][0], data["extra"])])
            )
            for j, i, v, g in slots:
                self.assertEqual(old[j], (i, v))
                self.assertEqual(extended[j], (i, v))
                values = [
                    x
                    for key in ["append_min", "coprime_min"]
                    for k, x in [data[key]]
                    if k == j
                ]
                self.assertTrue(values)
                self.assertTrue(all(gcd(x, data["determinant"]) == g for x in values))
            counts = data["all_pairs"]
            self.assertEqual(counts["pass16"], first)
            self.assertFalse(counts["pass60"])
            self.assertEqual(counts["exchanges"], comb(5005, 2) * comb(1430, 2))

    def test_physical_subset(self):
        _, H, M = ad.panel(4)
        I = tp.om.binary(H[M])[0]
        A = H[M[I]]
        V = H[M[[i for i in range(len(M) // 2) if i not in I][:7]]]
        d = abs(round(float(np.linalg.det(A))))
        self.assertEqual(d, 1)
        result = tp.classify(tp.residues(A, V, d), d)
        count = 0
        for i, j in combinations(range(len(V)), 2):
            for x, y in combinations(range(len(A)), 2):
                U = A.copy()
                U[[x, y]] = V[[i, j]]
                count += abs(round(float(np.linalg.det(U)))) == 1
        self.assertEqual(len(result["pass60"]), count)
