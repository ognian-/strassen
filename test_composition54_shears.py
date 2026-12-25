"""Independent arithmetic and graph checks for the four late placements."""

from collections import Counter
from itertools import product
from math import comb
from pathlib import Path
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.shearphase import literal, pair
from composition.fortyfive.exchange import e


def rank(rows, p):
    H = [list(row) for row in rows]
    r = 0
    for j in range(len(H[0])):
        s = next((h for h in range(r, len(H)) if H[h][j] % p), None)
        if s is None:
            continue
        H[r], H[s] = H[s], H[r]
        for k in range(r + 1, len(H)):
            H[k] = [(x * H[r][j] - y * H[k][j]) % p for x, y in zip(H[k], H[r])]
        r += 1
    return r


def form(tape, i):
    a, b = divmod(i, 3)
    w = []
    for j, k in tape:
        x, y = divmod(j, 3)
        w += [(a * x + b * y) % 3] * (k % 42)
    return literal(w)


def raw(W, i):
    a, b = divmod(i, 3)
    w = []
    for t in W:
        if t in (1, -1):
            w.append(b)
            a = (a - t * b) % 3
        else:
            w.append(a)
            b = (b - t // 2 * a) % 3
    return w, 3 * a + b


class TestShears(TestCase):
    def test_isomorphism(self):
        R = past(54, "shearphase")
        P, Q = R["coordinates"]
        self.assertEqual(len(set(map(tuple, P))), 6 * 7**3)
        self.assertEqual(len(set(map(tuple, Q))), 3 * 7**2)
        A, B = pair()
        for i, (delta, t, a, b) in enumerate(A):
            f, x, y, z = P[i]
            self.assertEqual(delta, -int(f + x + y == 0 and z > 0))
            self.assertEqual(t, i)
            self.assertEqual(P[a], [(f + 1) % 6, (x + 1) % 7, y, (y + z) % 7])
            self.assertEqual(P[b], [(f + 3) % 6, x, (y + 1) % 7, z])
        for i, (delta, t, a, b) in enumerate(B):
            f, u, v = Q[i]
            self.assertEqual(delta, ((v != 0) - (u != 0)) * (not f))
            self.assertEqual(t, i)
            self.assertEqual(Q[a], [(f + 1) % 3, 2 * u % 7, 4 * v % 7])
            self.assertEqual(Q[b], [f, (u + 1) % 7, (v + 1) % 7])
        self.assertEqual(R["reachable"][:2], [6 * 7**5 * 8] * 2)
        self.assertEqual(
            R["inputs"][1], [comb(28, 7) // 7 + 4] + [comb(28, 7) // 7] * 6
        )

    def test_group(self):
        R = past(54, "alllabels")
        f = R["phase"]
        self.assertEqual([rank(f, p) for p in (2, 3)], [4, 5])
        self.assertEqual(rank([[int(x == 1) for x in row] for row in f], 7), 8)
        for i, j in [(0, 1), (2, 5), (3, 7), (4, 6)]:
            # independent residues with the same parity
            self.assertEqual(rank([(r[i], r[j]) for r in f], 3), 2)
        for key, d in [("center", 4), ("values", 16)]:
            T, B = R[key]
            self.assertEqual(rank(B, 7), d)
            for tape, row in zip(T, B, strict=True):
                readings = [form(tape, i) for i in range(1, 9)]
                for s in readings:
                    self.assertFalse(any(s[:3]))
                if d == 4:
                    self.assertEqual([readings[i - 1][3] for i in (1, 3, 4, 5)], row)
                    self.assertTrue(all(u == v == 0 for *_, u, v in readings))
                else:
                    self.assertTrue(all(s[3] == 0 for s in readings))
                    self.assertEqual([x for s in readings for x in s[4:]], row)
        self.assertEqual(R["addressed"], [24 * n for n in R["scalar"]])
        self.assertEqual(R["scalar"][-1], 16 * 243 * 7**28)

    def test_loops(self):
        R = past(54, "balanced")
        a = [x for block in R["tape"] for x in block]
        s = Path("composition/campaign54_shears.md").read_text().split("```")[1]
        self.assertEqual(
            a, [{"a": 1, "A": -1, "b": 2, "B": -2}[c] for c in s if c.strip()]
        )
        other = (
            [-1, -2] * 4
            + [-1, 2, 1, -2, -1, -2, -1, 2, -1, 2, 1, 2, 1, -2, -1, 2]
            + [-1, -2, 1, 2, -1, -2, 1, 2, -1, -2, -1, 2, -1, 2, 1, -2]
            + [-1, -2, -1, 2, -1, -2, 1, 2, 1, 2, -1, -1, -2, -1, 2, 2]
        )
        for W in (a, other):
            self.assertEqual(len(W), 56)
            forms = Counter(3 * x + y for x, y in zip(raw(W, 3)[0], raw(W, 1)[0]))
            self.assertEqual(forms, dict.fromkeys(range(1, 9), 7))
            for i in range(1, 9):
                w, j = raw(W, i)
                self.assertEqual(j, i)
                self.assertEqual(Counter(w), {0: 14, 1: 21, 2: 21})
                f, x, y, z, u, v = literal(w)
                self.assertEqual(f + x + y + u, 0)
                self.assertTrue(z * v)
                if W == a:
                    self.assertEqual(list(literal(w)), R["loop"][i - 1])
            for seq, d in [(W, 1), ([-t for t in reversed(W)], -1)]:
                for tag, delta in enumerate([-1, d, d, d], 1):
                    v = e.old.reading("late" + str(tag), tuple(seq))
                    self.assertEqual(
                        [x - y for x, y in zip(v[:9], v[9:])], [0] + [delta] * 8
                    )

    def test_shortest(self):
        S = past(54, "separations")
        self.assertEqual(len(S["pairs"]), 24)
        self.assertEqual(sum(r[1] for r in S["pairs"]), 0)
        self.assertEqual(S["one"], sum(r[1] for r in S["singles"]))
        self.assertEqual(S["one"] + S["none"], 4**28)
        self.assertEqual(
            [
                (a, b)
                for a, b in product(range(7, 42, 7), repeat=2)
                if a + b < 42 and not (a + 3 * b) % 6
            ],
            [(21, 7)],
        )
        Z = past(54, "lookahead")
        self.assertEqual(Z["words"][-1][2], S["one"])
        self.assertEqual(max(t[1] for t in Z["words"]), 668)
        self.assertEqual(Z["counts"][8][1:3], [35619974, 35090477])
        for j, (k, total, n, A, B) in enumerate(Z["counts"]):
            self.assertEqual(sum(row[j][1] for case, row in Z["graphs"]), total)
            self.assertEqual(sum(row[j][2] for case, row in Z["graphs"]), n)
            for b, T in enumerate((A, B)):
                self.assertEqual(sum(T), total - n)
                self.assertEqual(
                    [
                        sum(
                            h[t]
                            for _, row in Z["graphs"]
                            if len(h := row[j][b + 3][0]) > t
                        )
                        for t in range(len(T))
                    ],
                    T,
                )
                if k <= 8:
                    self.assertLessEqual(len(T), 2)
                else:
                    self.assertEqual(len(T), 29 - k)
            if k == 9:
                self.assertEqual(A, B)
                self.assertEqual(B, [0, 473844] + [0] * 17 + [55653])

    def test_lift(self):
        A = past(54, "obligations")
        self.assertEqual(
            A["types"],
            [
                [28, 15, 255, 3506],
                [28, 63, 255, 16],
                [28, 255, 255, 401860],
                [29, 0, 255, 97498],
            ],
        )
        self.assertEqual(
            list(map(sum, zip(*A["junction"]))),
            [97498, 44506, 31253, 329623, 1829948, 1808856, 1808856, 3522, 16, 0, 0],
        )
        S = past(54, "silence")
        self.assertEqual(S["free"], [[28, 3120], [29, 976]])
        Z = past(54, "lookahead")["graphs"]
        for (c, n, R), (d, h, miss, T), (z, counts) in zip(
            S["graphs"], A["graphs"], Z, strict=True
        ):
            self.assertEqual((c, n, 0, c), (d, h, miss, z))
            g = e.graph(tuple(c))
            self.assertEqual(sum(t[4] for t in T if t[2] == 255), counts[5][2])
            self.assertEqual(
                sum(t[4] for t in T) + sum(m for V, _ in R for k, m in V if k == 0),
                18750,
            )
            for _, _, x, y, _, _, _, early, _, late in T:
                for k, mask, path in [(28, x, early), (29, y, late)]:
                    if mask != 255:
                        continue
                    p, i, q = path
                    self.assertGreaterEqual(q, 1)
                    self.assertEqual(len(p), k + 1)
                    self.assertEqual(p[0], p[-1])
                    self.assertIn(c[3], p)
                    self.assertNotIn(p[0], p[1:-1])
                    self.assertTrue(all(a != b for a, b in zip(p, p[2:])))
                    readings = literal(raw(e.old.spelling(g, p, c[2]), i)[0])
                    self.assertEqual(sum(readings[:3]), 0)
                    self.assertTrue(readings[3])

    def test_conflict(self):
        S = past(54, "lastletter")
        self.assertEqual(S["depths"][-2:], [30746, 0])
        P, W, free, i, m, g = S["conflict"]
        graph = e.graph(tuple(S["case"]))
        self.assertEqual(P[:10], S["path"])
        self.assertIn(S["case"][3], P)
        self.assertEqual(W, list(e.old.spelling(graph, P, S["case"][2])))
        self.assertEqual(m[:9], m[9:])
        self.assertEqual(free, [1, -1])
        self.assertNotIn(W[-1], free)
        for u in free:
            A = e.old.reading("late1", (*W[:-1], u))
            self.assertNotEqual(A[i], A[9 + i])
            if u == 1:
                self.assertEqual(list(A), g)
