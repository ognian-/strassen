"""Reconstruct integral writes, contractions and compressed rational ranks."""

import json
import unittest
from pathlib import Path

import numpy as np
from sympy import Matrix
from sympy import Rational as Q

from composition.fiftyfive import threeframes as t


def archive():
    return json.loads(
        (Path(__file__).parent / "artifacts/campaign55/threeframes.json").read_text()
    )


class ThreeFrames(unittest.TestCase):
    def test_quotients(self):
        for row in archive()["frames"]:
            groups = {}
            for s, w, n in row["terms"]:
                h = Matrix(list(map(Q, w))) * Matrix(1, 12, list(map(Q, n)))
                k = tuple(map(Q, s))
                groups[k] = groups.get(k, 0) + h if k in groups else h
            t.verify(list(groups.items()))
            for indices, _, count, obstruction in row["compressions"]:
                active = [j for j in range(12) if (j % 6) // 2 in indices]
                self.assertEqual(
                    sum(m.extract(active, active).rank() for m in groups.values()),
                    count,
                )
                self.assertEqual(obstruction is None, count == 7 * len(indices))

    def test_traversal(self):
        rows = archive()["writes"]
        self.assertEqual(sum(r["lists"] for r in rows), 3468582)
        for row in (rows[2], rows[7]):
            R = [list(t.matrices())[k] for k in row["labels"]]
            D = {x: t.eye(3) for x in t.AXES[:3]}
            P, *_ = t.build(R, D, D)
            buckets = {}
            for s, n, w in P:
                buckets.setdefault(tuple(s), []).append((w, n))
            cost = 0
            for group, path in zip(buckets.values(), row["farthest"], strict=True):
                for i, j, z in path:
                    u, v = group[i]
                    a, b = group[j]
                    cost += np.count_nonzero(a) + np.count_nonzero(v)
                    u[:] += z * a
                    b[:] -= z * v
                    self.assertLessEqual(max(abs(u).max(), abs(b).max()), 1)
            self.assertEqual(cost, row["prices"][-1][0])
            tensor(P)


def tensor(P):
    target = np.einsum("ni,nj,nk->ijk", *(np.stack(z) for z in zip(*P)))
    for a in range(2):
        for b in range(2):
            for j in range(6):
                target[2 * a + b, 6 * b + j, 6 * a + j] -= 1
    if target.any():
        raise ValueError("wrong array")
