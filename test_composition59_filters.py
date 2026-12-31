"""Independent real coefficient reductions for the three overlapping restrictions."""

import json
import unittest
from itertools import product

import numpy as np
import sympy as sp

from composition.campaign59 import ARCHIVE
from composition.fiftyeight.exterior import vectors
from composition.fiftynine import cross, polar


class Reduction:
    """Incremental elimination in a small odd residue field, separate from the QQ replay."""

    def __init__(self, copy=None):
        self.rows = {} if copy is None else dict(copy.rows)

    def push(self, x):
        v = np.asarray(x, dtype=np.int64).ravel() % 1009
        while v.any():
            i = int(np.argmax(v != 0))
            if i not in self.rows:
                self.rows[i] = (pow(int(v[i]), -1, 1009) * v) % 1009
                break
            v = (v - v[i] * self.rows[i]) % 1009
        return len(self.rows)

    def rank(self, rows):
        for v in rows:
            self.push(v)
        return len(self.rows)


def vec(row, n):
    return [row.get(k, 0) for k in range(n)]


def square(turn):
    w = np.array([[0, -1], [1, 0]]) if turn else np.eye(2, dtype=int)
    return [
        np.einsum("i,kl,j->iklj", x, w, y).ravel()
        for x, y in product(np.eye(2, dtype=int), repeat=2)
    ]


def flat(a):
    return np.concatenate([[int(x.real), -int(x.imag)] for x in a])


class Filters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for tag in ("filters", "cross", "polar"):
            setattr(cls, tag, json.loads((ARCHIVE / (tag + ".json")).read_text()))

    def test_splittings(self):
        src = vectors()
        left, right = [np.array([vec(x[i], 4) for x in src]) for i in [0, 1]]
        got = []
        for mask in range(128):
            a = left[[k for k in range(7) if mask >> k & 1]]
            b = right[[k for k in range(7) if not mask >> k & 1]]
            x, y = 4 - Reduction().rank(a), 4 - Reduction().rank(b)
            if x * y:
                got.append([mask, x, y, x * y])
        self.assertEqual(self.filters["splits"], got)
        self.assertEqual(len(got), 36)
        for (i, j, p, a, b), (m, n, answers) in zip(
            cross.PAIR, self.cross["restrictions"], strict=True
        ):
            self.assertEqual((i, j), (m, n))
            self.assertEqual(Reduction().rank(answers), 3)
            for (x, y), z in zip(((p, p), (p, b), (a, p)), answers, strict=True):
                np.testing.assert_array_equal((left @ x) * (right @ y), 0)
                np.testing.assert_array_equal(
                    np.array(x).reshape(2, 2)
                    @ [[0, -1], [1, 0]]
                    @ np.array(y).reshape(2, 2),
                    np.array(z).reshape(2, 2),
                )
        self.assertEqual(
            [sorted(d) for _, _, _, d in self.filters["images"]],
            [[], [36, 47], [72, 93], [36, 47], [72, 93], [18, 115], [18, 115]],
        )

    def test_four_points(self):
        # Use the actual slot factors to produce both complexified block determinants.
        slots = []
        for a, b in vectors():
            x, y = sp.Matrix(2, 2, vec(a, 4)), sp.Matrix(2, 2, vec(b, 4))
            l, r = x[:, 0] - sp.I * x[:, 1], y[0, :] - sp.I * y[1, :]
            slots.append((l * r, l * r.conjugate()))
        p, q, z = sp.symbols("p q z", real=True)
        s = sum(
            (c * slots[k][0] for c, k in zip([p, q, z], [1, 2, 5], strict=True)),
            sp.zeros(2),
        )
        self.assertEqual(
            s.det().expand(), (-2 * p * q + (p - q) * z - sp.I * (p + q) * z).expand()
        )
        self.assertEqual(s.subs({p: 1, q: -1, z: -1}), slots[0][0])
        b = sp.Matrix([s[0, 1] - s[1, 0], (s[0, 1] - s[1, 0]).conjugate()]).jacobian(
            [p, q, z]
        )
        self.assertEqual(b.nullspace(), [sp.Matrix([-1, 1, 1])])
        for a, d in slots:
            self.assertEqual(a.det(), 0)
            self.assertEqual(d.det(), 0)
        self.assertEqual(
            sp.Matrix.hstack(*(v.reshape(4, 1) for _, v in slots)).rank(), 4
        )

    def test_cross_real(self):
        ordinary = []
        # Real products with input order (output, contraction) on both sides.
        for k in range(3):
            for i, j in product(range(2), repeat=2):
                v = np.zeros((3, 4, 4), dtype=int)
                v[k, 2 * i : 2 * i + 2, 2 * j : 2 * j + 2] = np.eye(2)
                ordinary.append(v)
        for c0, r in zip(
            ((1,), (1, 1j), (1, 1 + 1j), (1, 1j, 1 + 1j)),
            self.cross["experiments"],
            strict=True,
        ):
            M = []
            for i, f, c in product(range(4), (1, 1j, 1 + 1j, 1 - 1j), c0):
                u, w, v, h = map(flat, cross.factors(i, f, c))
                M.append([np.outer(u, v), np.outer(u, h), np.outer(w, v)])
            k = Reduction().rank(M)
            self.assertEqual(r["joint"], k)
            self.assertEqual(k + 12 - Reduction().rank(M + ordinary), r["ordinary"])
            self.assertEqual(r["E"] + r["ordinary"] + r["excess"], k)
        self.assertEqual(
            [r["ordinary"] for r in self.cross["experiments"]], [4, 6, 7, 12]
        )

    def test_membership(self):
        local = [np.outer(vec(x, 4), vec(y, 4)).ravel() for x, y in vectors()]
        pre = Reduction()
        self.assertEqual(
            pre.rank(np.kron(x, y) for x, y in product(local, repeat=2)), 49
        )
        goal = Reduction(pre)
        self.assertEqual(
            goal.rank(np.kron(x, y) for x, y in product(square(False), square(True))),
            65,
        )
        free = Reduction()
        self.assertEqual(
            free.rank(
                np.kron(x, y)
                for x, y in product(np.eye(16, dtype=int), local + square(True))
            ),
            176,
        )
        self.assertEqual(len(self.polar), 20)
        for bank in self.polar:
            t = bank["mark"]
            self.assertEqual(Reduction().rank(bank["basis"]), 3)
            np.testing.assert_array_equal(np.array(bank["basis"]) @ t, 0)
            self.assertEqual(Reduction().rank(square(False) + bank["readings"]), 4)
            self.assertEqual(Reduction().rank(bank["readings"]), 4)
            self.assertEqual(bank["projected"], 4)
            maps = [Reduction(x) for x in (pre, goal, free)]
            for a, z in polar.interior(t):
                for x in local:
                    for m in maps:
                        m.push(np.kron(x, vec(a, 16)))

            def stage(maps):
                x, y, d = [
                    len(a.rows) - b for a, b in zip(maps, [49, 65, 176], strict=True)
                ]
                return [x, y, d, x - y]

            for order, readings in zip(
                ("000111", "010101"), bank["orders"], strict=True
            ):
                test = [Reduction(m) for m in maps]
                self.assertEqual(stage(test), readings[0][1:])
                self.assertEqual(readings[-1], [27, 27, 15, 2, 12])
                ptr = [iter([(1, 0), (0, 1), (1, 1)]) for _ in range(2)]
                for b, r in zip(map(int, order), readings[1:], strict=True):
                    a, _ = polar.term(t, *polar.stems(bank["axes"])[b], *next(ptr[b]))
                    for m in test:
                        m.push(vec(a, 256))
                    self.assertEqual(stage(test), r[1:])
