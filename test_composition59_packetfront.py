"""Replay selected prescriptions by comparing every early decision directly."""

import json
from functools import reduce
from itertools import combinations, product
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fortyseven.common import past


def table(A, C, degree):
    data = past(54, "maskreplay")
    D = {x: b for x, _, _, b in data["packets"]}
    V = {tuple(t): c for t, c in data["coefficients"] if len(t) <= degree}

    def options(K):
        return product(*(data["axes"][j] for j in K))

    out = {}
    for y in options(C):
        rows = {}
        for x in options(A):
            w = sorted(x + y)
            if any(D[u] >> v & 1 for u, v in combinations(w, 2)):
                continue
            rows[x] = sum(
                V.get(t, 0) for i in range(1, degree + 1) for t in combinations(w, i)
            )
        if rows:
            out[y] = {x for x, v in rows.items() if v == min(rows.values())}
    return out


class TestEarly(TestCase):
    def test_complete(self):
        D = json.loads((ARCHIVE / "packetfront.json").read_text())
        self.assertEqual(D["cuts"], 34442)
        for data, p, q in zip(D["families"], [5, 6, 1], [36, 28, 2400], strict=True):
            for pool, n in [(False, 34442), (True, 396)]:
                rows = [r for r in data if (r[1] == 0) == pool]
                self.assertEqual(sum(r[6] for r in rows), n)
                self.assertTrue(all(r[3] == r[4] for r in rows))
                self.assertEqual(max(r[3] for r in rows), p)
                self.assertEqual(max(r[5] for r in rows), q)

    def test_36(self):
        F = table([0, 2, 3, 8], [1, 5], 3)
        B = {(0, 7, 12, 59), (0, 7, 13, 59), (0, 7, 17, 59), (0, 8, 15, 59)}
        self.assertEqual(len(set.union(*F.values())), 36)
        self.assertTrue(all(B & S for S in F.values()))
        for x, y in combinations([(3, 29), (3, 31), (3, 33), (6, 29)], 2):
            self.assertFalse(F[x] & F[y])

    def test_triples(self):
        G = table([3], [0, 1, 5], 2)
        H = table([3], [0, 1, 5], 3)
        forced = [
            (0, 3, 29),
            (0, 3, 30),
            (0, 3, 32),
            (2, 6, 29),
            (0, 5, 33),
            (0, 3, 35),
        ]
        for t, x in zip(forced, [12, 13, 14, 15, 16, 18], strict=True):
            self.assertEqual(G[t], {(x,)})
        self.assertTrue(
            all(S & {(12,), (14,), (15,), (16,), (18,)} for S in H.values())
        )
        self.assertEqual(H[0, 3, 30], {(12,), (13,)})
        T = table([5], [3], 3)
        self.assertEqual(len([s for s in T.values() if len(s) == 1]), 5)

    def test_removal(self):
        D = json.loads((ARCHIVE / "packetnerve.json").read_text())
        self.assertEqual(len(D["peeling"]), 792)
        fails = [0, 0]
        other = [0, 0]
        count = 0
        for p, a, f in D["cores"]:
            E = [set(z) for _, _, z in f]
            if any(
                x & y and x & z and y & z and not x & y & z
                for x, y, z in combinations(E, 3)
            ):
                fails[p] += 1
                continue
            other[p] += 1
            self.assertLessEqual(len(E), 6)
            for k in range(1, len(E) + 1):
                for X in combinations(E, k):
                    count += 1

                    # Exhaust disjoint client families, then try exactly that many purchases.
                    def packed(t):
                        return all(x.isdisjoint(y) for x, y in combinations(t, 2))

                    bound = max(
                        i
                        for i in range(1, k + 1)
                        if any(map(packed, combinations(X, i)))
                    )
                    self.assertTrue(
                        any(
                            all(set(t) & x for x in X)
                            for t in combinations(set.union(*X), bound)
                        ),
                        (p, a, X, bound),
                    )
        self.assertEqual(fails, [67, 68])
        self.assertEqual(other, [5, 3])
        self.assertEqual(count, 344)

    def test_triad(self):
        D = json.loads((ARCHIVE / "packetnerve.json").read_text())
        self.assertEqual(D["cores"][0][:2], [0, 5])
        names = D["names"]

        def members(x):
            return {v for i, v in enumerate(names) if x >> i & 1}

        V = D["cores"][0][2]
        witnesses = [V[i] for i in (0, 3, 4)]
        self.assertEqual([members(c) for _, c, _ in witnesses], [{19}, {15}, {19, 29}])
        x, y, z = [set(e) for _, _, e in witnesses]
        self.assertFalse(x & y & z)
        self.assertEqual(
            [members(next(iter(K))) for K in (x & y, x & z, y & z)],
            [{0, 7}, {1, 7}, {1, 8}],
        )

    def test_fixed(self):
        D = json.loads((ARCHIVE / "packettrim.json").read_text())
        good = [0, 0]
        bad = [0, 0]
        count = 0
        for p, m, a, c, t, R in D["residual"]:
            self.assertFalse(a & c)
            self.assertEqual((a | c) & m, a | c)
            if t:
                x, y, z = [set(R[j][1]) for j in t]
                self.assertTrue(x & y and x & z and y & z)
                self.assertFalse(x & y & z)
                bad[p] += 1
                continue
            good[p] += 1
            E = [set(w) for x, w in R]
            self.assertLessEqual(len(E), 6)
            for k in range(1, len(E) + 1):
                for X in combinations(E, k):
                    count += 1
                    masks = {
                        sum(1 << j for j, w in enumerate(X) if z in w)
                        for z in set.union(*X)
                    }
                    cover = next(
                        i
                        for i in range(1, k + 1)
                        if any(
                            reduce(int.__or__, q) == (1 << k) - 1
                            for q in combinations(masks, i)
                        )
                    )
                    self.assertTrue(
                        any(
                            all(not v & w for v, w in combinations(B, 2))
                            for B in combinations(X, cover)
                        ),
                        (p, m, a, c, X),
                    )
        self.assertEqual((good, bad, count), ([44, 28], [564, 462], 2744))

    def test_fixed_witness(self):
        W = table([3], [0, 1, 2], 3)
        for h, pair in [
            ((0, 4, 8), (12, 15)),
            ((1, 4, 7), (12, 16)),
            ((2, 3, 7), (15, 16)),
        ]:
            self.assertEqual(W[h], {(i,) for i in pair})
