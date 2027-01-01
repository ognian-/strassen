"""Cross-check every gallery mask with direct conjugation and thin QR."""

import json
import unittest
from decimal import Decimal, localcontext
from itertools import combinations
from math import comb
from pathlib import Path

import numpy as np

from composition.fiftynine.gocstep import FORM
from composition.sixty import broken as b
from composition.sixty import broken_bounds
from composition.sixty import broken_return as joint

FILE = Path(__file__).with_name("artifacts") / "campaign60" / "broken.json"


def physical(m, A):
    with localcontext() as ctx:
        ctx.prec = 120
        x = (1 + Decimal(5).sqrt()) / 2 if m == 5 else Decimal(3).sqrt()

        def val(u):
            if isinstance(u, tuple):
                r, s, d = u
                return float((r + s * x) / d)
            return float(u)

        return np.array([[val(u) for u in row] for row in A])


def requests(m, t, sign):
    x = 2 * np.cos(np.pi / m)
    pair = (np.array([[-1, x], [0, 1]]), np.array([[1, 0], [x, -1]]))
    D = np.array([[x, -2], [2, -x]])
    E = np.array([[0, 1], [1, 0]])
    rows = [np.eye(2)]
    for s in (sign,) if sign else (1, -1):
        for start in range(2):
            h = np.eye(2)
            for k in range(m + 1):
                rows.append(h @ (D + s * t * E) @ np.linalg.inv(h))
                h = h @ pair[(start + k) % 2]
    W = np.array(
        [
            np.einsum("i,ab,j->iabj", u, h, v).ravel()
            for h in rows
            for u in np.eye(2)
            for v in np.eye(2)
        ]
    )
    return W[np.unique(W.round(11), axis=0, return_index=True)[1]]


def conics(m):
    x = b.gallery_d(m)[0]
    A = b.purchase(b.I, b.I)[:]
    ends = (6, 1, 8, 6) if m == 5 else (6, 6, 6, 5)
    points = [(0, 1, 0), (0, 1, x), (1, 1, 0), (2, 0, 1), (3, 1, 1)] + [
        (k, 3, r) for k, r in enumerate(ends)
    ]
    for q in points:
        A.append(tuple(10 * z for z in b.apply(*b.conic(x, *q))))
    return A


class Broken(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = json.loads(FILE.read_text())

    def cross(self, m, A, W, proof, masks=None):
        Z = physical(m, A)
        self.assertEqual(len(Z), proof["count"])
        # These are actual products before readout.
        self.assertLess(
            np.linalg.svd(Z.reshape(-1, 4, 4), compute_uv=False)[:, 1].max(), 1.0e-9
        )
        if masks is None:
            masks = list(combinations(range(len(Z)), proof["loss"]))
        self.assertEqual(len(masks), proof["patterns"])
        if "keep_bits" in proof:
            keep = [
                [i for i in range(len(Z)) if w >> i & 1] for w in proof["keep_bits"]
            ]
        else:
            keep = [sorted(set(range(len(Z))) - set(e)) for e in masks]
        for k, e in zip(keep, masks, strict=True):
            self.assertEqual(len(k), proof["width"])
            self.assertFalse(set(k) & set(e))
        M = Z[keep]
        q, r = np.linalg.qr(M.transpose(0, 2, 1))
        Y = np.linalg.solve(r, (W @ q).transpose(0, 2, 1)).transpose(0, 2, 1)
        self.assertLess(abs(Y).sum(axis=2).max(), 100)
        self.assertLess(np.linalg.norm(Y @ M - W, axis=2).max(), 0.001000001)
        self.assertLessEqual(proof["gain_milli"], 100000)
        self.assertLessEqual(proof.get("squared_error_1e12", 0), 10**6)

    def test_retained(self):
        self.assertEqual(len(self.panel["retained"]), 20)
        for row in self.panel["retained"]:
            m, j, p, s = (row[k] for k in ("order", "start", "planes", "sign"))
            t = float(b.amplitudes(m, p, s))
            if p == 2 and not s:
                c = np.cos(np.pi / m)
                t = (
                    0.001
                    * np.sqrt((1 + c * c) / (1 - c * c))
                    / np.cos(np.pi / (10 if m == 5 else 6))
                )
            W = requests(m, t, s)
            for r, proof in zip((1, 3), row["proofs"], strict=True):
                A = b.gallery_offer(m, j, p, s, b.select(m, j, p, r, s))
                self.assertEqual(len(A), 13 + p + r)
                if s and p == 2:
                    Z = b.gallery_offer(m, j, p, -s, b.select(m, j, p, r, -s))
                    self.assertEqual(A[:14], Z[:14])
                self.cross(m, A, W, proof)

    def test_fresh(self):
        self.assertEqual(len(self.panel["fresh"]), 12)
        for row in self.panel["fresh"]:
            m, n, s = (row[k] for k in ("order", "width", "sign"))
            if n == 11:
                A = conics(m)
                W = requests(m, 1 / 65536, 0)
                self.cross(m, A[:12], W, row["proofs"][0])
                self.cross(m, A, W, row["inside_only"])
                self.cross(m, b.twelve_offer(m, 0), W, row["proofs"][1])
                B = A[:12] + b.outside(m)
                self.cross(
                    m, B, W, row["out_of_span"], list(combinations(range(14), 2))[:-1]
                )
                for i, g in enumerate(((0, 7, 8), (1, 3, 9), (2, 4, 10), (5, 6, 11))):
                    masks = [(a, z) for a in g for z in range(13) if a != z]
                    self.cross(m, A[:12] + [A[12 + i]], W, row["late"][i], masks)
                continue
            t = 0.0011 if n <= 13 else 0.0031 if n <= 15 else 1 / 16
            W = requests(m, t, s)
            A = b.twelve_offer(m, s) if n == 12 else b.fresh_offer(m, n, s)
            self.cross(m, A[:-1], W, row["proofs"][0])
            self.cross(m, A, W, row["proofs"][1])
        for n in (12, 14):

            def common(s, n=n):
                return (
                    b.twelve_offer(6, s)[:8] if n == 12 else b.fresh_offer(6, n, s)[:12]
                )

            self.assertEqual(common(1), common(-1))

    def test_thresholds(self):
        self.assertEqual(b.thresholds(), self.panel["boundaries"])
        self.assertEqual(
            broken_bounds.verify(), self.panel["common_prefix"]["fresh_large"]
        )
        for t in (b.PLANE[0], b.PLANE[1]):
            self.assertEqual(
                9 * t * t > (88 + 48 * t + 7 * t * t) * b.EPS**2, t == b.PLANE[1]
            )
        self.assertEqual(b.LINE[1] - b.LINE[0], b.Q(1, 10**10))
        U = np.array(
            [
                [z.get(ij, 0) for _, _, z in FORM]
                for ij in ((1, 1), (1, 2), (2, 1), (2, 2))
            ]
        )
        for a, c in combinations(U.T, 2):
            self.assertEqual(np.linalg.matrix_rank([a, c]), 2)

    def test_roles(self):
        data = self.panel["transfer"]
        self.assertEqual(data["fixed"]["losses"], comb(93, 2))
        self.assertFalse(data["fixed"]["bad"])
        self.assertEqual(data["distribution"]["frequencies"], [258, 416, 144, 18, 4])
        self.assertEqual(
            sorted(v for _, s in data["after_first"] for v in s), list(range(70, 91))
        )
        late = [{tuple(v) for v in row["bad"]} for row in data["after_second"]]
        self.assertEqual([len(s) for s in late], [23, 27])
        self.assertFalse(late[0] & late[1])
        # Check sample rank failures directly on the surviving physical rows.
        B, d, L = joint.base()
        self.assertTrue(np.array_equal(B @ L, d * np.eye(70, dtype=np.int64)))
        for k, last in enumerate(joint.LAST):
            A = np.vstack([B, joint.roles(joint.FIXED + [last])])
            for pair in [(28, 41), (70, 78), (70, 72), (40, 90), (83, 91)]:
                M = np.delete(A, pair, axis=0)
                self.assertEqual(bool(len(joint.null(M, 7))), pair in late[k])
        self.assertEqual(json.loads(json.dumps(joint.run())), data)


if __name__ == "__main__":
    unittest.main()
