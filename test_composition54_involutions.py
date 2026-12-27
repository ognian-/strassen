"""Independent counts and integer checks for the two-pair theorems."""

from collections import Counter
from itertools import combinations, product
from math import gcd, prod
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyfour.common import past
from composition.fiftyfour.extensionframes import Field
from composition.fiftyfour.involutions import total
from composition.fiftythree.rigidboxes import target


def frames():
    points = [(0, 1), (1, 1), (2, 1), (1, 0)]
    choices = [(x,) for x in points] + [((1, 0), (0, 1)), ()]
    good = []
    for b in product(choices, repeat=4):
        if sum(map(len, b)) != 6:
            continue
        Q = Matrix(
            [
                [x * x * u, x * x * v, x * y * u, x * y * v, y * y * u, y * y * v]
                for (x, y), S in zip(points, b, strict=True)
                for u, v in S
            ]
        )
        if Q.det() % 3:
            good.append([[*S, *[(0, 0)] * (2 - len(S))] for S in b])
    return np.array(points), np.array(good)


class TwoPairs(TestCase):
    def test_all_ternary(self):
        # Use every first frame, every second frame, and every relative
        # projectivity. No conjugacy reduction or mixed-slope normalization.
        P, A = frames()
        self.assertEqual(len(A), 76)
        J = np.array([[0, 1], [-1, 0]])
        counts = Counter()
        for a, b, c, d in product(range(3), repeat=4):
            if (a * d - b * c) % 3 == 0 or next(x for x in (a, b, c, d) if x) != 1:
                continue
            R = np.array([[a, b], [c, d]])
            M = np.stack([P @ J @ P.T, P @ J @ R @ P.T], axis=-1)
            B = np.einsum("xyk,axik,byjk->abyxij", M, A, A) % 3
            # Ranks of the blocks padded with two rows and columns.
            r = np.any(B, axis=(-2, -1)).sum(axis=(-2, -1))
            s = (B[..., 0, 0] * B[..., 1, 1] - B[..., 1, 0] * B[..., 0, 1]) % 3
            r += np.count_nonzero(s, axis=(-2, -1))
            self.assertEqual(int(r.min()), 12)
            counts[int(np.count_nonzero(r == 12))] += 1
        self.assertEqual(counts, {16: 17, 24: 6, 76: 1})
        r = past(54, "framepairs")[1]
        self.assertEqual(r["all_relative"], sum(i * j for i, j in counts.items()))
        self.assertEqual(r["coupled"], 48)

    def test_fields(self):
        for row in past(54, "framepairs") + past(54, "extensionframes"):
            q = row["field"]
            counts = Counter()
            for c in row["classes"]:
                for k, v in c["histogram"].items():
                    counts[k] += v * c["conjugates"]
            self.assertEqual(sum(counts.values()), row["all_relative"])
            self.assertEqual(
                counts.pop("coordinate") + counts.pop("basis", 0), total(q)["split"]
            )
            self.assertEqual(+Counter(total(q)["types"]), counts)
        self.assertEqual(
            [r["field"] for r in past(54, "involutions") if r["types"]["mixed1"]],
            [7, 11, 13, 17, 19],
        )

    def test_extension_translation(self):
        # Enumerate unordered sets, then every intercept, without orbit
        # counting. Check the characteristic-two exception to division by two.
        for r in past(54, "extensionframes"):
            q = r["field"]
            F = Field(q)
            n = 0
            for X in combinations(range(q), 4):
                z = 1
                for x in X:
                    z = F.add[z, x]
                omit = {
                    w
                    for i, j in combinations(X, 2)
                    for w in (F.add[i, j], F.add[F.add[i, j], 1])
                }
                n += sum(F.add[b, b] == z and b not in omit for b in range(q))
            h = next(
                c["histogram"] for c in r["classes"] if c["relative"] == [1, 1, 0, 1]
            )
            self.assertEqual(h.get("mixed1", 0), n * (q - 1))
            self.assertEqual(n, {4: 0, 8: 16, 9: 45}[q])

    def test_integer_correction(self):
        a = past(54, "latticefour")
        self.assertEqual(a["identity"], np.diag([12, -4, 4, -12]).tolist())
        for n, H, v, w, d in a["small_indices"]:
            T = [(n + u) * (n + y) for y in [2, -2] for u in [1, -1]]
            self.assertEqual(abs(prod(H)), v * w)
            self.assertEqual(abs(d), (v * w) ** 2)
            self.assertEqual(abs(d) == 1, n % 12 in (2, 10))
            self.assertEqual(
                H,
                [
                    12 * k // (gcd(t, 12) * gcd(s, 12))
                    for t, s, k in zip(T, reversed(T), [12, -4, 4, -12], strict=True)
                ],
            )
        for p in a["outputs"][:2]:
            P = p["products"]
            self.assertEqual(len({tuple(s) for s, b, w in P}), 14)
            # Check all basis products using Python integer arithmetic.
            for i, j in product(range(4), range(8)):
                y = [sum(s[i] * b[j] * w[o] for s, b, w in P) for o in range(8)]
                self.assertEqual(y, target(4)[i, j].tolist())
