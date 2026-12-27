"""Independent geometry and determinant checks for the LV diagonal assessment."""

import json
import unittest
from itertools import product
from math import gcd, prod
from pathlib import Path

import numpy as np

from composition import planar_pilot as planar
from composition.lv_pilot import diagonals


def spiral(count):
    z = 0j
    step = 1
    positions = []
    for i in range(1, count + 1):
        for _ in range(2):
            for _ in range(i):
                positions.append((int(z.real), int(z.imag)))
                if len(positions) == count:
                    return positions
                z += step
            step *= 1j


def parity(n, h):
    mask = 0
    for j in range(h):
        if n & 1:
            mask |= 1 << j
            n = 3 * n + 1
        n //= 2
    return mask


def rows_for(p, starts):
    # Directly expand every matching in the labelled product basis.
    groups = [{}, {}]
    trees = planar.trees(p)
    for j, t in enumerate(trees):
        matching = planar.matching(planar.dyck(t))
        pairs = [(i, u) for i, u in enumerate(matching) if i < u]
        for chosen in product(*pairs):
            mask = sum(1 << i for i in chosen)
            x, y = starts[mask]
            for group, line in zip(groups, (x + y, x - y)):
                group.setdefault(line, [0] * len(trees))[j] += (-1) ** sum(chosen)
    return [[g[k] for k in sorted(g)] for g in groups]


def residue(rows, mod=1009):
    a = np.asarray(rows, dtype=np.int64) % mod
    det = 1
    for j in range(len(rows)):
        candidates = np.flatnonzero(a[j:, j])
        if not len(candidates):
            return 0
        if candidates[0]:
            i = j + candidates[0]
            a[[i, j]] = a[[j, i]]
            det = -det
        v = int(a[j, j])
        det = det * v % mod
        upper = a[j, j + 1 :] * pow(v, -1, mod) % mod
        a[j + 1 :, j + 1 :] = (
            a[j + 1 :, j + 1 :] - a[j + 1 :, j : j + 1] * upper
        ) % mod
    return det


class Diagonals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = (
            Path(__file__).parent / "artifacts" / "campaign55_pilot" / "diagonals.json"
        )
        cls.archive = json.loads(path.read_text())
        cls.points = spiral(4**7)

    def test_histograms(self):
        for row in self.archive["histograms"]:
            p = row["pairs"]
            n = 4**p
            W = {parity(i, 2 * p): i for i in range(1, n + 1)}
            self.assertEqual(len(W), n)
            W = {m: i for m, i in W.items() if m.bit_count() == p}
            self.assertEqual(W, diagonals.representatives(p))
            P = {m: self.points[i - 1] for m, i in W.items()}
            A, B = rows_for(p, P)
            self.assertEqual([len(A), len(B)], [r[0] for r in row["lines_and_rank"]])
            d = row["dimension"]
            for name, a, b, det in row["minors"]:
                self.assertEqual(a + b, d)
                if name in ("first", "last"):
                    rows = A[:d] if name == "first" else A[-d:]
                else:
                    rows = A + B if name == "forward" else B + A
                    rows = [rows[i] for i in diagonals.independent(rows)]
                    self.assertEqual(len(rows), d)
                self.assertEqual(residue(rows), det % 1009)
            self.assertEqual(gcd(*(m[-1] for m in row["minors"])), 1)

    def test_six(self):
        ex = self.archive["six"]
        self.assertEqual(json.loads(json.dumps(diagonals.example())), ex)
        for actual, name in ((True, "north"), (False, "north_on_mask")):
            selected = [
                m
                for m, n in ex["mask_start"]
                if self.points[n - 1 if actual else m][1] > 0
            ]
            self.assertEqual(len(selected), 8)
            row = []
            for w in ex["basis"]:
                pairs = tuple(zip(map(int, w[::2]), map(int, w[1::2])))
                row.append(
                    sum(
                        prod(((m >> i) & 1) - ((m >> j) & 1) for i, j in pairs)
                        for m in selected
                    )
                )
            self.assertEqual(row, ex[name])
        self.assertEqual(ex["north_counts_over_80"], [[29, 35], [32, 32]])
        self.assertEqual(ex["hybrid_det"], -1)
        self.assertEqual(ex["decision"]["signed_offsets"][0], [0] * 6)


if __name__ == "__main__":
    unittest.main()
