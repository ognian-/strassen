"""Independent witnesses for the LXII calibration claims."""

from fractions import Fraction as Q
from itertools import accumulate, permutations, product
from unittest import TestCase

from composition.sixtyone.calibrations import old
from composition.sixtyone.calibrationsflags import S, statistics
from composition.sixtyone.displaced49 import W, base, solver
from composition.sixtytwo import calibrationsphase as bp
from composition.sixtytwo.calibrationsflags import quote
from composition.sixtytwo.calibrationsorder import SHIFT, kernel


def data(name):
    return old(62, "calibrations" + name)


class Calibration(TestCase):
    def test_isomorphism(self):
        D = data("gold")
        self.assertEqual(len(D["orbits"]), 30)
        self.assertEqual(sum(m for x, m, w, c in D["orbits"] if w is None), 862)
        self.assertEqual(D["slopes"], [0] + [1 << i for i in range(9)])
        self.assertEqual(
            [x for x, y, a, b in D["missed_pairs"] if 1632 not in (a, b)], [0, 32489]
        )
        # Five physical integer terms. Their largest absolute coordinate is checked before rescaling.
        terms = [
            ((0, 1), (30, -10), (1, 0), (1, 1)),
            ((15, 15), (1, 0), (0, 1), (3, 4)),
            ((3, 5), (0, 1), (2, 3), (4, 7)),
            ((15, 0), (1, 0), (1, -1), (1, 2)),
            ((3, 0), (0, 1), (1, -1), (2, 1)),
        ]
        for i, j, k, l in product(range(2), repeat=4):
            value = sum(x[i] * y[j] * u[k] * v[l] for x, y, u, v in terms)
            self.assertEqual(
                value, 15 * ((i == k and j == l) + 2 * (0, 1, 1, 2, 3)[i + j + k + l])
            )

    def test_both(self):
        D = {
            p
            for p in permutations(range(5))
            if all((q - r) % 5 in (1, 4) for q, r in zip(p, p[1:] + p[:1], strict=True))
        }
        for a, b, x, y, L, Z in data("both"):
            self.assertEqual(sum(z for k, z in Z), 14400)
            self.assertEqual(
                {(tuple(p), tuple(q)) for p, q in L},
                set(product(D, repeat=2)) if a == b else set(),
            )
            self.assertEqual(min(k for k, z in Z if k), 46 if a == b else 57)
            self.assertEqual((x, y), (3, 3 if b[0] == 0 else 2))

    def test_real_pencil(self):
        for row in W:
            p, a, b, c, d, e, f = solver(base)(row)
            self.assertEqual((p, p, p), (e + f, b - d, c - a))
        D = old(61, "displaced49")
        for i, (t, Z, protect, main, plain) in enumerate(D["fixed"] + [D["variable"]]):
            self.assertTrue(
                all(sum(a * b for a, b in zip(t, z, strict=True)) == 0 for z in Z)
            )
            if i not in (1, 5):
                self.assertEqual(sum(z[0] != z[3] for z in Z), 1)
            else:
                self.assertEqual(t, [1, 0, 0, -1])
            self.assertEqual(
                [int(main["peak"]), int(plain["peak"])],
                [
                    [290, 296],
                    [294, 300],
                    [320, 326],
                    [3126, 3162],
                    [2988, 3024],
                    [655, 664],
                ][i],
            )
            for V in (main, plain):
                self.assertEqual(len(V["prices"]), 76)
                self.assertTrue(all(V["parity"]))

    def test_two_subtrees(self):
        # If two vertices remain in the right child the first 1 after
        # their common prefix has the same location on every one.
        for h in range(2, 7):
            patterns = [
                p for r in range(1, h + 1) for p in product(range(2), repeat=r) if p[-1]
            ]
            for d in range(h):
                hits = [p for p in patterns if p[:d] == (0,) * d and sum(p) == 1]
                views = {
                    tuple(x[: len(p)] == p for p in hits)
                    for x in product(range(2), repeat=h)
                    if x[d]
                }
                for r in range(d, h):
                    self.assertTrue(
                        all(
                            len(
                                {
                                    tuple((*q, 1, *v)[: len(p)] == p for p in hits)
                                    for v in product(range(2), repeat=h - r - 1)
                                }
                            )
                            == 1
                            for q in product(range(2), repeat=r)
                        )
                    )
                self.assertTrue(views)
        for k in (2, 3):
            self.assertLessEqual(k, 2 * ((1 << (k - 1)) - 1))
        m, V = data("orbit")
        self.assertEqual((m, len(V), sum(t for q, t, v in V)), (3888, 12, 0))
        self.assertEqual(len(old(61, "calibrationsorbit")["raw"]), 703)

    def test_ninth_term(self):
        # t=1/z, a0=a/z, u0=u/z. Check through z^1, y=0.
        for a, d, n, u, x in product((1, 2), repeat=5):
            for y in (10**7, 10**8):
                f = ((a * y + (u * y) ** 4 - a * y * (u * y) ** 2) ** 2 - 1) * (
                    n + 4 * d * x
                ) ** 2 * y * y + 1
                self.assertEqual(
                    (f - 1 + y**9 // 2) // y**9 % y,
                    (-2 * a * u**6 * (n * n + 8 * d * (n * x + 2 * d * x * x))) % y,
                )

    def test_books(self):
        E = ((1, 2, 16), (2, 2, 13), (1, 3, 14), (2, 3, 11))
        D = ((1, 2, 16), (2, 2, 13))
        z, X, Y = bp.axes(E)
        w, U, V = bp.axes(D)
        for t, (A, B) in enumerate(
            zip(bp.axis(X, U, 6), bp.axis(Y, V, 6), strict=True), 1
        ):
            actual = bp.bm.front(
                (max(sum(x), sum(y)), sum(c))
                for seq in product(*([D] * t + [E] * (6 - t)))
                for x, y, c in [zip(*seq, strict=True)]
            )
            self.assertEqual(
                actual, tuple((p, v + w * t + z * (6 - t)) for p, v in bp.combine(A, B))
            )
        self.assertEqual([h for h, C, W in data("phase")], [61, 62])

    def test_prefix(self):
        for q in range(5):
            for k in range(4):
                z, m = kernel(q, k)
                A = [0] * (9 * k + 1)
                for t in range(k):
                    for steps in product(SHIFT, repeat=t):
                        A[2 * k + sum(steps)] += q**t * 32 ** (k - t)
                self.assertEqual(list(accumulate(A, initial=0)), z)
                self.assertEqual(m, 32**k)
        for t, *items in data("order"):
            if t == 4096:
                self.assertTrue(all(z[2] == 0 for z in items))
        oldp = old(61, "calibrationsweight")["plans"]
        # At sweep tariff 45842 the support line touches the two rival bounds.
        p = 45842
        fee = 5 * p - 76
        F = oldp[-1][1]
        A = oldp[-2][1]
        five = F[4][0] + p * F[4][1] + 5 * fee
        for j, ((b, y, *_), (x, s, *rest)) in enumerate(zip(F, A, strict=True), 1):
            if j == 5:
                continue
            val = min(b + p * y, x + 2 * s + 2 + (p - 2) * (y + 1)) + j * fee
            self.assertEqual(val == five, j in (4, 6))
            self.assertGreaterEqual(val, five)
            self.assertGreaterEqual(y + 5 * j, F[4][1] + 25)

        p = 199
        fee = Q(4 * p) - Q(368, 3)
        V = F[4][0] + p * F[4][1] + 5 * fee
        self.assertEqual(
            [j for j, (b, y, *rest) in enumerate(F, 1) if b + p * y + j * fee <= V],
            [2, 5, 8],
        )
        for _, listings, _ in oldp:
            for j, (b, y, *rest) in enumerate(listings, 1):
                self.assertGreaterEqual(b + p * y + j * fee, V)
                self.assertGreaterEqual(y, F[j - 1][1])
                self.assertGreaterEqual(b + 2 * y, A[j - 1][0] + 2 * A[j - 1][1])

    def test_mask(self):
        H, D = statistics(3, 5, 7, 5)
        for loss in (8, 400):
            a, b, c, d, v = quote(H, D, [(23 * S, loss * S)])
            self.assertTrue(b <= c <= a and max(v) <= c and d <= c)
        for k, t, a, b, c, d, V in data("flags"):
            self.assertTrue(b <= c <= a and max(V) <= c and d <= c)

    def test_bans(self):
        X = data("moves")
        for _, rows in X["jets"]:
            for mode, c, (n, a, b, d), eg in rows:
                self.assertTrue(n >= a >= b >= d)
                if mode == 0:
                    self.assertFalse(b)
                self.assertEqual(bool(d), bool(eg))
        for t, (x, y), (u, v) in X["clock"]:
            self.assertEqual((x, y), (126 - t, 126))
            self.assertEqual(u, max(x, 63))
            self.assertEqual(Q(v), 126 - Q(125 * t, 125 + t))
        self.assertEqual(len(X["rights"]), 8)
        for record in X["rights"]:
            for count, loss, (cap, menu), plan, first in record:
                self.assertEqual(count, sum(n for k, n in loss))
                self.assertTrue(all(set(s) & set(plan) for s in menu))

    def test_noroot(self):
        for key, T in data("forest").items():
            self.assertEqual(
                sum(a for r, y, z, a, w in T), {"A": 16100, "C": 349489}[key]
            )
            for r, y, z, a, (s, depth, x, L, K) in T:
                self.assertTrue(0 <= y <= z)
                self.assertEqual(max(v for v, R in L), x + y)
                self.assertEqual(K[0], x + z)
                self.assertEqual(sum(depth), len(K[1]))
