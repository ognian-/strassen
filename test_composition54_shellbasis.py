"""Matrix checks independent of the graph and peeling checks in shellbasis."""

from itertools import combinations, product
from math import comb
from unittest import TestCase

from sympy import Matrix, eye, zeros

from composition.fiftyfour import shellbasis as sb
from composition.fiftyfour.common import past


def spiral(R):
    """Trace by unit steps, without the closed coordinate maps."""
    x = y = 0
    yield x, y
    dx, dy = 1, 0
    for length in range(1, 2 * R + 2):
        for _ in range(2):
            for _ in range(length):
                x += dx
                y += dy
                if max(abs(x), abs(y)) > R:
                    return
                yield x, y
            dx, dy = -dy, dx


def full_incidence(R, r, points):
    incidence = zeros(sb.width(R, r) + 1, len(points))
    for j, p in enumerate(points):
        a, b = sb.edge(R, r, p)
        incidence[a, j] = -1
        incidence[b, j] = 1
    return incidence


class SquareBasis(TestCase):
    def test_orders(self):
        archive = past(54, "shellbasis")
        # Independent rank bounds from the single-name problem.
        incumbent = past(54, "ringcharge")["full"]
        self.assertEqual(len(incumbent), len(archive["boards"]))
        for row, (R, r, largest, *_rest) in zip(
            archive["boards"], incumbent, strict=True
        ):
            self.assertEqual(
                (row["board"], row["jump"], row["dimension"]), (R, r, largest)
            )
        # Independent finite lists and a full signal for each largest receiver.
        for R in range(1, 5):
            P = list(spiral(R))
            for r in range(1, 2 * R + 1):
                k = sb.width(R, r)
                sizes = []
                for i, (x, y) in enumerate(P):
                    L = [
                        (a, b)
                        for a, b in P[i + 1 :]
                        if max(abs(x - a), abs(y - b)) == r
                    ]
                    sizes.append(len(L))
                    if len(L) == k:
                        W = full_incidence(R, r, L)
                        self.assertEqual(abs(W[1:, :].det()), 1)
                        self.assertEqual(Matrix.ones(1, k + 1) * W, zeros(1, k))
                self.assertEqual(max(sizes), k)
                self.assertEqual(sizes[P.index(sb.largest_centre(R, r))], k)

    def test_one_loss(self):
        for R, r in ((1, 2), (3, 1), (2, 2), (3, 4)):
            x, y = sb.largest_centre(R, r)
            S = list(spiral(R))
            L = [
                (u, v)
                for u, v in S[S.index((x, y)) + 1 :]
                if max(abs(u - x), abs(v - y)) == r
            ]
            C = full_incidence(R, r, L)
            k = len(L)
            peak = 0
            for i in range(k + 1):
                A = C.copy()
                A.row_del(i)
                D = A.inv()
                self.assertEqual(D * A, eye(k))
                self.assertLessEqual(set(D), {-1, 0, 1})
                peak = max(peak, max(sum(x != 0 for x in row) for row in D.tolist()))
            self.assertEqual(peak, k)

    def test_box_determinants(self):
        for radii in ((4,), (2, 3), (2, 1, 1)):
            for center in ((0,) * len(radii), (5, -12, 4)[: len(radii)]):
                ranges = [
                    range(a - r, a + r + 1) for a, r in zip(center, radii, strict=True)
                ]
                L = [
                    p
                    for p in product(*ranges)
                    if any(
                        abs(x - a) == r
                        for x, a, r in zip(p, center, radii, strict=True)
                    )
                ]
                W = zeros(sb.volume(radii), len(L))
                for j, p in enumerate(L):
                    for i, t in sb.column(radii, p).items():
                        W[i, j] = t
                self.assertEqual(abs(W.det()), 1)

    def test_lost_check_coordinates(self):
        for item in past(54, "shellbasis")["losses"]:
            k, t = item["k"], item["lost"]
            H = item["check_columns"]
            n = len(H)
            b = n - k
            self.assertEqual(H[-b:], [1 << i for i in range(b)])
            self.assertEqual(item["patterns"], [comb(n, i + 1) for i in range(t)])
            if t == 2:
                self.assertLessEqual(n + 1, 2**b)
                self.assertGreater(n, 2 ** (b - 1))
            else:
                self.assertLessEqual(2 * n, 2**b)
                self.assertGreater(2 * (n - 1), 2 ** (b - 1))
            if k > 8:
                continue
            # Encode the actual largest list. Every erased triple or pair has
            # a unimodular repair using only the surviving rows.
            R, r = (1, 2) if k == 5 else (1, 1)
            L = list(spiral(R))[-k:]
            C = full_incidence(R, r, L)[1:, :]
            self.assertEqual(abs(C.det()), 1)
            P = Matrix(b, n, lambda i, j, H=H: H[j] >> int(i) & 1)
            A = C.col_join(-P[:, :k] * C)
            self.assertLessEqual(set(A), {-1, 0, 1})
            self.assertEqual(P * A, zeros(b, k))
            for lost in combinations(range(n), t):
                rows = next(
                    I
                    for I in combinations(range(b), t)
                    if abs(P.extract(I, lost).det()) == 1
                )
                kept = [j for j in range(n) if j not in lost]
                restored = -P.extract(rows, lost).inv() * P.extract(rows, kept)
                self.assertEqual(restored * A[kept, :], A[list(lost), :])

    def test_balanced_readback(self):
        for k in range(2, 15):
            rows = sb.balanced(k)
            B = Matrix(k, k, lambda i, j, rows=rows: rows[i] >> int(j) & 1)
            encoder = B.inv()
            self.assertTrue(all(x.is_Integer for x in encoder))
            encoder = encoder.col_join(-Matrix.ones(1, k) * encoder)
            peak = 0
            for i in range(k + 1):
                A = encoder.copy()
                A.row_del(i)
                D = A.inv()
                peak = max(peak, max(sum(x != 0 for x in row) for row in D.tolist()))
            self.assertEqual(peak, (k + 2) // 2 + k % 2)
