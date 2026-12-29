"""Independent small families, basis changes and gate support."""

from itertools import combinations
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from composition.fiftyfour import _addresses as ad
from composition.fiftyseven._stops import legal, minor, modify
from composition.fiftyseven.closing import compile_solver
from composition.fiftyseven.direct import family


class Suppliers(TestCase):
    def test_orders(self):
        for size, family_ in enumerate(legal()):
            for p, (w, m) in family_.items():
                self.assertEqual(len(w), size)
                self.assertEqual(m.bit_count(), size)
                self.assertEqual(p, tuple(ad.permute(list(range(14)), w)))
                self.assertEqual(sum(1 << (int(a, 16) % 7) for a in w), m)

    def test_readback(self):
        A = np.array([[1, 4, 0], [1, 3, 7], [0, 2, 1], [3, 2, 1]])
        for i, j in [(0, 1), (2, 3)]:
            k = [0, 2]
            rows = [i, j]
            d, B = minor(A, k, rows)
            if abs(d) != 1:
                continue
            R = np.eye(3, dtype=int)
            R[k] = A[rows]
            C = modify(A, A, k, rows, B)
            self.assertTrue(np.array_equal(C @ R, A))
        d, B = minor(A, [0, 1], [0, 1])
        self.assertEqual(d, -1)
        R = np.eye(3, dtype=int)
        R[:2] = A[:2]
        self.assertTrue(np.array_equal(modify(A, A, [0, 1], [0, 1], B) @ R, A))

    def test_classes(self):
        with TemporaryDirectory() as loc:
            exe = compile_solver(loc, "_private")
            rng = np.random.default_rng(34911)
            for m in (11, 65, 435):
                G = rng.integers(-2, 3, (6, m))
                P = np.vstack((np.eye(6, dtype=int), rng.integers(-1, 2, (4, 6))))
                G[:, :6] = np.eye(6, dtype=int)
                X = abs(P @ G)
                results = family(exe, G, P)
                for r, y in enumerate(results):
                    best = -1
                    size = 0
                    for ids in combinations(range(len(P)), r):
                        block = X[list(ids)]
                        if any(
                            not np.any((b == 1) & (block.sum(axis=0) == 1))
                            for b in block
                        ):
                            continue
                        size += 1
                        best = max(best, int((block == 1).any(axis=0).sum()) - r)
                    self.assertEqual((y["families"], y["covered"]), (size, best))
