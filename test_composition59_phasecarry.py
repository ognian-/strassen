"""Replay the literal prefixes and the entire family of phase tests."""

import json
from itertools import combinations
from os.path import commonprefix
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftyseven.pending import Chart, liv, reset


def walk(C, a, s, bits):
    while s:
        opts = []
        for w in C.widths:
            if w <= len(s):
                for k, v in enumerate(C.A[a]):
                    z = liv.word(C.S[a][1], True, s[:w], k)
                    if bits.startswith(z):
                        opts.append((w, v, len(z)))
        [(w, a, l)] = opts
        bits = bits[l:]
        s = s[w:]
    return a, bits


class TestPhase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = json.loads((ARCHIVE / "phasecarry.json").read_text())

    def test_flag(self):
        for m, charts, _, _, joins in self.D["modes"]:
            C = Chart(m, True)
            u, v, *_ = reset(C)[-1]
            for restart, z, n, tests in joins:
                self.assertGreater(tests[1][0][0], tests[0][0][0])
                for i, ((val, stale, l, b, r, p), _) in enumerate(tests):
                    a, y = walk(C, 0, u, p)
                    self.assertEqual(y[0], str(z))
                    a, y = walk(C, 0 if z else a, v, y[1:])
                    self.assertEqual((len(p), 0 if restart else a, y), (l, b, ""))
                    t = l + 10 * (n + i) - (n - i) // 2 - i
                    self.assertEqual(t % 8, r)
                    opt, R, g = charts[i][0][b][2:5]
                    self.assertEqual(
                        [val, stale], [t + max(opt) + g[r], t + max(opt) + R]
                    )

    def test_edits(self):
        for m, charts, _, summary, _ in self.D["modes"]:
            C = Chart(m, True)
            self.assertEqual(len(summary), 8)
            for i, (rows, _, pack) in enumerate(charts):
                self.assertEqual(len(pack), {1: [6, 4], 2: [6, 8]}[m][i])
                for a, _, _, R, g, _, plan, proof in rows:
                    self.assertEqual((R, len(plan)), (1, 2))
                    [[(mask, n, p, W)]] = proof
                    s = liv.head(m)[i:]
                    self.assertEqual(n, len(s))
                    for z in [p, *W]:
                        self.assertEqual(walk(C, a, s, z)[1], "")
                    size = len(p) - len(commonprefix([p, *W]))
                    self.assertEqual(size, 2 * m)
                    self.assertEqual(
                        g, [int((r + len(p)) % 8 < size) for r in range(8)]
                    )
                    self.assertEqual(
                        mask, sum(1 << r for r, z in enumerate(g) if not z)
                    )

    def test_widths(self):
        T = json.loads((ARCHIVE / "flush.json").read_text())
        self.assertEqual(len(T["visits"]), 80)
        U = {(b, b - c) for _, _, _, b, c, *_ in T["visits"]}

        def nclasses(types, w):
            return len(
                {
                    tuple((r + b) // w > (r + b - d) // w for b, d in types)
                    for r in range(w)
                }
            )

        for w, (n, k, A) in enumerate(T["widths"], 1):
            self.assertEqual(nclasses(A, w), n)
            self.assertEqual(nclasses(sorted(U), w), n)
            self.assertTrue(set(map(tuple, A)) <= U)
            if w == 8:
                self.assertEqual((n, k), (8, 4))
                self.assertFalse(any(nclasses(B, 8) == 8 for B in combinations(U, 3)))
        self.assertEqual(nclasses(sorted(U), 711), 14)

    def test_distance(self):
        D = json.loads((ARCHIVE / "phasewindows.json").read_text())
        T = D["types"]
        for w, q, weak, _, plans in D["fixed"]:
            rows = {tuple((r + b) % w < d for b, d in T) for r in range(w)}
            self.assertEqual(len(rows), q)

            def separation(columns, rows=rows):
                return min(
                    (
                        sum(x[j] != y[j] for j in columns)
                        for x, y in combinations(rows, 2)
                    ),
                    default=None,
                )

            self.assertEqual(separation(range(len(T))), weak)
            if w <= 2:
                continue
            for k, plan in enumerate(plans, 1):
                self.assertGreaterEqual(separation(plan), k)
            if w == 8:
                self.assertEqual([len(x) for x in plans], [4, 8, 12])
                self.assertEqual(
                    separation(
                        [j for j in range(14) if T[j] not in [[25, 4], [28, 2]]]
                    ),
                    3,
                )
        for w, d, H in D["translated"]:
            for k, plan in enumerate(H, 1):
                self.assertTrue(
                    all(
                        sum(((x + j) % w < d) != ((y + j) % w < d) for j in plan) >= k
                        for x, y in combinations(range(w), 2)
                    )
                )
