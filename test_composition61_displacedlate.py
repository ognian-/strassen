import unittest
from itertools import combinations

import numpy as np

from composition.sixtyone import displacedlate as d
from composition.sixtyone.calibrations import old


class Prefix(unittest.TestCase):
    def test_exact_design(self):
        b = d.b
        basis = b.purchase(b.I, b.I) + [b.apply(b.E, (2, 1, 1, 2))]
        D, E = b.response(b.gallery_d(6)), b.response(b.E)
        for moved, rank in ((True, 15), (False, 13)):
            merged = []
            for e in (-1, 1):
                t = e * b.TINY / 5
                requested = (
                    [b.add(u, t, v) for u, v in zip(D, E, strict=True)]
                    if moved
                    else [
                        D[1],
                        D[2],
                        b.add(D[0], 1, D[3]),
                        b.add(b.add(D[0], -1, D[3]), t, b.add(E[0], -1, E[3])),
                    ]
                )
                self.assertEqual(len(b.normals(basis + requested)), 4)
                merged += basis + requested
            self.assertEqual(16 - len(b.normals(merged)), rank)

    def test_physical(self):
        r = old(61, "displacedlate")
        self.assertEqual(r["factors_1e12_over_11"], d.SEED)
        self.assertEqual(len(r["cases"]), 18)
        self.assertEqual(d.buy(-1)[:11], d.buy(1)[:11])
        self.assertNotEqual(d.buy(-1)[11], d.buy(1)[11])
        self.assertEqual(sum(row["patterns"] for _, _, row in r["cases"]), 630)
        for sign, t, row in r["cases"]:
            if row["loss"] != 2:
                continue
            h = np.array(d.buy(sign), dtype=float)
            x = 3**0.5
            s = np.array([[-1, x], [0, 1]])
            a = np.array([[1, 0], [x, -1]])
            C = np.array([[x, -2], [2, -x]]) + float(d.Q(t)) * sign * np.array(
                [[0, 1], [1, 0]]
            )
            targets = [np.eye(2)]
            u = np.eye(2)
            for i in range(12):
                targets.append(u @ C @ np.linalg.inv(u))
                u = u @ (s if i % 2 == 0 else a)
            Y = np.asarray([d.b.response(tuple(m.ravel())) for m in targets]).reshape(
                -1, 16
            )
            survive = np.asarray(
                [np.delete(h, j, axis=0) for j in combinations(range(14), 2)]
            )
            w = Y @ np.linalg.pinv(survive)
            self.assertLess(
                np.linalg.norm(w, ord=1, axis=2).max(), row["gain_milli"] / 1000
            )
            self.assertLess(
                np.linalg.norm(w @ survive - Y, axis=2).max() ** 2,
                row["squared_error_1e12"] * 1e-12,
            )
