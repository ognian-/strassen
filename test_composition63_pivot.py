"""Independent spectral, adaptive and simultaneous checks for LXIII."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import product

from composition.fortyseven.common import past
from composition.sixty.bridgewalk import sign_tables


def contact(x, y):
    return sum(
        a * b * (-1) ** ((i & j).bit_count())
        for i, a in x.items()
        for j, b in y.items()
    )


def decode(z):
    K, a, b = z
    return [{i: Q(m) for i, m in zip(K, q) if Q(m)} for q in (a, b)]


class PivotTests(unittest.TestCase):
    def test_gaussian(self):
        D = past(63, "pivotpre")
        self.assertEqual(D["unordered_pairs"], 470)
        forbidden = 0
        for z, readings, answers, hidden in D["labels"]:
            h = [complex(r, i) for r, i in z]
            self.assertEqual(sum(r * r for r in h), 0)
            self.assertEqual(len(readings), 10)
            selected = 2 if h[1] + 1j * h[2] else 1
            self.assertTrue(all(v & selected for v in readings))
            forbidden += hidden
        self.assertEqual(forbidden, 4)

    def test_cash(self):
        D = past(63, "pivotcash")
        self.assertEqual(len(D["bills"]), 12)
        self.assertTrue(all(v == [[2, True]] for a, b, v in D["bills"]))
        m, i, j, T, paths = D["tree"]
        self.assertEqual(len(paths), 42)
        self.assertEqual(m, 2)
        for k, (b, w) in enumerate(paths):
            self.assertEqual(len(w), 4)
            self.assertEqual(b, sum(bool(t * buy) for r, a, t, buy in w))
            self.assertTrue(1 <= b <= 2)
            for raw in product((-1, 1), repeat=4):
                z = T
                for (r, a, t, buy), g in zip(w, raw):
                    self.assertIn(r, [0, i, j])
                    self.assertEqual(z[:3], [r, a, buy])
                    live = g * t
                    z = z[3][0 if not live else 1 + int(buy and live * g < 0)]
                self.assertEqual(z, k)
        self.assertEqual(Counter(v[0] for v in paths), {1: 18, 2: 24})

    def test_rectangles(self):
        paired = past(63, "pivotpaired")["boards"]
        for n, b in enumerate(past(60, "batchdistance")["partial"]):
            R, S, wins = paired[n]
            old = [[{i: Q(u), j: Q(v)} for i, j, u, v in b[f]] for f in "PQ"]
            self.assertEqual(len(wins), 9)
            for i, j, w in wins:
                self.assertTrue(w)
                for r, z in product(range(len(R[i])), range(len(S[j]))):
                    row = decode(R[i][r])
                    col = decode(S[j][z])
                    self.assertTrue(
                        all(contact(x, y) == 1 for x, y in product(row, old[1]))
                    )
                    self.assertTrue(
                        all(contact(x, y) == 1 for x, y in product(old[0], col))
                    )
                    self.assertEqual(
                        [r, z] in w,
                        all(contact(x, y) == 1 for x, y in product(row, col)),
                    )

    def test_odd_gain(self):
        b = past(60, "batchdistance")["partial"][0]
        old = [[{i: Q(u), j: Q(v)} for i, j, u, v in b[f]] for f in "PQ"]
        for s, r, t in past(63, "pivotmultiples")["slots"]:
            self.assertEqual(len(r) + len(t), 6 - (s % 2 == 0) - (s % 3 == 0))
            self.assertEqual(contact(dict(r), dict(t)), s * s)
            self.assertTrue(all(contact(dict(r), y) == s for y in old[1]))
            self.assertTrue(all(contact(x, dict(t)) == s for x in old[0]))
        self.assertEqual(
            [s for s, *_ in past(63, "pivotmultiples")["slots"]], [1, 2, 3, 6]
        )

    def test_every_mixed_edge(self):
        T = sign_tables()

        def slots(s, i, j):
            return [x * 16 + y for x, y in product(T[s][i], T[s][j])]

        extra = {n: r for n, r, proof in past(63, "pivotextra")}
        meets = {(n, i): v for n, i, t, v in past(63, "pivotmeet") if v}
        panels = past(61, "pivotmixed")["masks"]
        self.assertEqual({n for n, i in meets}, {21})
        for n, rows, cols, wins in past(63, "pivotpaired")["mixed"]:
            G = panels[n]["groups"]
            old = [
                [{k: Q(x, 4) for k, x in zip(slots(s, i, j), w)} for i, j, w in side]
                for s, side in enumerate(G)
            ]
            own = []
            for side, g, *_ in panels[n]["tests"]:
                own.append(old[side][[e[:2] for e in G[side]].index(g)])
            y = contact(*own)
            for k, l in product(range(len(rows)), range(len(cols))):
                good = all(
                    contact(x, z) == y
                    for x, z in product(decode(rows[k]), decode(cols[l]))
                )
                self.assertEqual(good, [k, l] in wins)
            if wins:
                k, l = wins[0]
                R, C = decode(rows[k]), decode(cols[l])
            elif n in extra:
                R = [own[0], dict(extra[n])]
                C = decode(cols[0])
            else:
                R = decode(rows[0])
                C = decode(meets[n, 0])
            self.assertTrue(all(contact(x, z) == y for x, z in product(R, C)))
            self.assertTrue(
                all(contact(x, z) == contact(own[0], z) for x, z in product(R, old[1]))
            )
            self.assertTrue(
                all(contact(x, z) == contact(x, own[1]) for x, z in product(old[0], C))
            )
        self.assertEqual(set(extra), {19, 23, 26})

    def test_punctured_span(self):
        import numpy as np

        from composition.sixtyone.spinorplanes import L

        D = past(63, "pivotspan")
        self.assertEqual(D["bad"], [0] * 5)
        self.assertEqual([a[-1] for a in D["span"]], [470, 470])
        self.assertEqual(D["span"][1][1][3], [1, 13, 33])
        E = np.eye(8, dtype=complex)
        u = E[1] + 1j * E[2]
        v = E[1] - 1j * E[2]
        U = np.einsum("i,ijk->jk", u, L)
        V = np.einsum("i,ijk->jk", v, L)
        z = U @ E[4]
        p = -V @ z / 4
        self.assertFalse(p @ p)
        self.assertTrue(np.array_equal(U @ p, z))
        self.assertFalse(np.any(np.einsum("i,ijk->jk", p, L) @ np.column_stack([v, z])))
        h = u + z
        self.assertFalse(h @ h)
        for t in (0, -1j, 1, 1 + 1j):
            F = (
                E
                + 2 * t * (np.outer(E[3], u) - np.outer(u, E[3]))
                - 2 * t**2 * np.outer(u, u)
            )
            M = F @ np.einsum("i,ijk->jk", h @ F, L) @ F.T
            self.assertTrue(np.array_equal(M @ p, z))
            self.assertTrue(np.array_equal(M @ v, U @ v + 4 * p + 4j * t * z))
