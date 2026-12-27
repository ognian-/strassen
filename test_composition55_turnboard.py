"""Cross-check the radius-twelve certificates without the inverse spiral map."""

import unittest

from composition.fiftyfive import turnboard as tb


def walk():
    pts = [(0, 0)]
    a, b = 1, 0
    for n in range(1, 26):
        for _ in range(2):
            for _ in range(n):
                x, y = pts[-1]
                pts.append((x + a, y + b))
            a, b = -b, a
    pts = pts[:625]
    lists = [
        {
            j
            for j, (u, v) in enumerate(pts)
            if i < j and max(abs(x - u), abs(y - v)) == 4
        }
        for i, (x, y) in enumerate(pts)
    ]
    G = [set() for _ in pts]
    for L in lists:
        for i in L:
            G[i] |= L - {i}
    return lists, G


class TurnBoard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.T, cls.G = walk()
        cls.data = tb.certificates()
        cls.panel = tb.run({}, {})

    def test_lists(self):
        T, G = tb.board()
        self.assertEqual(self.T, list(map(set, T)))
        self.assertEqual(self.G, [set(tb.bits(m)) for m in G])
        self.assertEqual(set().union(*self.T), {i for i, row in enumerate(G) if row})
        codes = [int(x, 16) for x in self.data["two_hex"]]
        for L in self.T:
            self.assertEqual(len(L), len({self.data["one"][i] for i in L}))
            words = [
                w for i in L for w, _ in zip(tb.bits(codes[i]), self.T[i], strict=True)
            ]
            self.assertEqual(len(words), len(set(words)))
            self.assertLess(max(words, default=-1), 714)

    def test_positive_leading_minors(self):
        # Fraction-free elimination instead of the replay's rounded Schur bound.
        S = self.data["joint_sites"]
        A = [[0] * len(S) for _ in S]
        entries = iter(self.data["joint_upper"])
        for i, s in enumerate(S):
            for j in range(i, len(S)):
                A[i][j] = A[j][i] = next(entries)
                if i != j and S[j] not in self.G[s]:
                    self.assertEqual(A[i][j], 0)
        self.assertGreater(
            sum(map(sum, A)) * 10000, 370148 * sum(A[i][i] for i in range(len(S)))
        )
        scale = 1
        for k, r in enumerate(A):
            self.assertGreater(r[k], 0)
            for i in range(k + 1, len(S)):
                for j in range(i, len(S)):
                    A[i][j], rem = divmod(r[k] * A[i][j] - r[i] * r[j], scale)
                    self.assertEqual(rem, 0)
            scale = r[k]

    def test_weighted_independence(self):
        S = self.data["joint_sites"]
        dual = dict(zip(S, self.data["dual"], strict=True))
        # Group all independent subsets of the positive support by cardinality.
        layer = [()]
        best = 0
        while layer:
            best = max(best, max(sum(dual[i] for i in t) for t in layer))
            layer = [
                t + (i,)
                for t in layer
                for i in S
                if dual[i] and (not t or t[-1] < i) and self.G[i].isdisjoint(t)
            ]
        self.assertEqual((best, sum(dual.values())), (5, 189))

    def test_paths(self):
        rows = self.panel["moving"]["rows"]
        # Truncated polynomials by backwards substitution in chronological order.
        F = [[] for _ in self.T]
        for i in reversed(range(len(F))):
            F[i] = [1] + [sum(F[j][d] for j in self.T[i]) for d in range(139)]
        self.assertEqual(len(rows), 138)
        self.assertTrue(all(f[139] == 0 for f in F))
        for m, start, maximum, low, high in rows:
            self.assertEqual(start, F[0][m])
            self.assertEqual(maximum, max(f[m] for f in F))
            self.assertTrue(maximum <= low <= high)
            if m >= 135:
                S = {i for i, f in enumerate(F) if f[m - 1] and self.G[i]}

                def clique(V, m=m):
                    if not V:
                        return 0
                    i = min(V)
                    return max(clique(V - {i}), F[i][m - 1] + clique(V & self.G[i]))

                self.assertEqual(low, high)
                self.assertEqual(low, clique(S))
        self.assertEqual(rows[134][3] - rows[134][2], 57122)

    def test_sequential_reader(self):
        sizes = [1]
        for n in range(1, 30):
            bundles, rest = divmod(sizes[-1], 5)
            sizes.append(bundles * 189 + rest * 38)
            self.assertTrue(5 * (sizes[-1] - 1) < 189 * sizes[-2] <= 5 * sizes[-1])
            self.assertEqual(
                (38**n - 1).bit_length() - (sizes[-1] - 1).bit_length(), int(n == 29)
            )
        S = self.panel["joint"]["sequential_reader"]
        self.assertEqual(S["sizes"], sizes[1:6])
        self.assertEqual(S["first_bit"], [29, sizes[-1], 152])
