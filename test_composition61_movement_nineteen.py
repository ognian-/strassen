"""Recompute individual switch paths without the bitmap recurrence."""

import unittest
from itertools import combinations

import numpy as np

from composition.sixtyone import movement_nineteen as p


def frequency(word, y, i):
    # For exact switch counts minimize lies, including a false zero.
    inf = 1000
    f = [[0] * 12] + [[inf] * 12 for _ in range(4)]
    for x, t in zip(word, y, strict=True):
        b = []
        for s, row in enumerate(f):
            v = []
            for g, d in enumerate(row):
                moved = min(f[s - 1][:g] + f[s - 1][g + 1 :]) if s else inf
                v.append(min(d, moved) + int((g + 1) * p.Q[x][i] % 13 != t))
            b.append(v)
        f = b
    return f


class TestMovementRounds(unittest.TestCase):
    def test_eight(self):
        for row in p.read("movement_nineteen", 61)["lower"]["receipts"]:
            w, y = row["word"], row["replies"]
            a, b = row["pair"]
            self.assertEqual(
                y[:10],
                [
                    g * p.Q[q][a] % 13
                    for g, q in zip(row["initial"] + [1] * 8, w[:10], strict=True)
                ],
            )
            f = frequency(w[:10], y[:10], b)
            self.assertEqual([f[k][row["h"] - 1] for k in (3, 4)], [3, 2])
            self.assertEqual(y[9:], [row["h"] * p.Q[q][b] % 13 for q in w[9:]])
            self.assertEqual(len(set(row["free"]) | set(row["seen"])), 7)

    def test_profiles(self):
        data = p.read("movement_seventeen_pool", 60)["unresolved"]
        self.assertEqual(len(data), 36)
        h = p.profile(np.array(data), p.W)
        self.assertEqual(p.fixed_impossible(h, 5), (1 << 36) - 1)
        for k in (0, 15, 35):
            A = [frequency(p.W, data[k], i) for i in range(4)]
            for j, (a, b) in enumerate(p.RIVALS):
                reserves = set()
                for s in range(5):
                    for ig, e in enumerate(A[a][s], 1):
                        if e > 4:
                            continue
                        for z in range(5):
                            for ih, l in enumerate(A[b][z], 1):
                                if l > 4:
                                    continue
                                v = ih * pow(ig, -1, 13) % 13
                                for ds in range(9 - s - z):
                                    for de in range(9 - e - l):
                                        reserves.add((ds, de, v))
                self.assertEqual(
                    reserves,
                    {
                        (s, e, v)
                        for s in range(5)
                        for e in range(5)
                        for v in range(1, 13)
                        if h[j, s, e, v] >> k & 1
                    },
                )

    def test_tail(self):
        data = p.read("movement_nineteen", 61)
        self.assertEqual(sum(r[1] for r in data["stats"]), 551)
        self.assertEqual(
            [data[k]["failures"][-1][-1] for k in ("opening", "middle", "final")],
            [788, 134, 0],
        )
        b = data["middle"]["example"][0]
        self.assertEqual(b[0], 1)
        z = p.expand(np.array([b]))
        w = p.W + (2, 11, 7)
        H = p.profile(z, w)
        for m in p.TWOS:
            r = p.residual(H, m)
            for k, y in enumerate(z.tolist()):
                # Individual predictor sets through both last questions.
                sets = []
                for i in range(4):
                    f = frequency(w, y, i)
                    v = set()
                    for s in range(5):
                        for g, e in enumerate(f[s], 1):
                            if e > 4:
                                continue
                            for q in range(1, 13):
                                if s + (q != g) > 4:
                                    continue
                                for t in range(1, 13):
                                    if s + (q != g) + (q != t) > 4:
                                        continue
                                    l = q * p.Q[m[0]][i] % 13
                                    u = t * p.Q[m[1]][i] % 13
                                    for a in range(1, 13):
                                        for c in range(1, 13):
                                            if e + (l != a) + (u != c) <= 4:
                                                v.add((a, c))
                    sets.append(v)
                self.assertEqual(
                    bool(r >> k & 1), any(a & b for a, b in combinations(sets, 2))
                )
