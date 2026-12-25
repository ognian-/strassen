from collections import defaultdict
from itertools import product
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftythree.overlaps import edit
from composition.fiftytwo.protocols import compatibility, r


class Readers(TestCase):
    def test_rounds(self):
        D = past(54, "rounds")
        self.assertEqual(len(D["edits"]), 192)
        for h, i, w, c, mask, g, start, T in D["edits"]:
            P = [p for j, p in enumerate(edit(i, w)) if mask >> j & 1]
            prefix = [p for p, t in zip(P, start) for _ in range(t)]
            tails = {
                (x, y): [p for p, t in zip(P, v) for _ in range(t)] for x, y, v in T
            }
            V = compatibility(h)
            for answers in product(range(2), repeat=len(prefix)):
                sets = [0, 0]
                for a in range(6):
                    if h >> a & 1 or a == 5:
                        d = sum((p >> a & 1) != b for p, b in zip(prefix, answers))
                        if d <= 1:
                            sets[d] |= 1 << a
                if not any(sets):
                    continue
                suffix = [] if g == 1 else tails[tuple(sets)]
                bank = prefix + suffix
                self.assertLessEqual(len(bank), 5)
                for tail in product(range(2), repeat=len(suffix)):
                    S = 0
                    for a in range(6):
                        if (h >> a & 1 or a == 5) and sum(
                            (p >> a & 1) != b for p, b in zip(bank, answers + tail)
                        ) <= 1:
                            S |= 1 << a
                    if not S:
                        continue
                    if c:
                        self.assertTrue(
                            all(
                                r.bill(S, t)[0][0] <= (60 if S & h else 72)
                                for t in (0, 1)
                            )
                        )
                    else:
                        self.assertTrue(all(t[S] for t in V))

    def test_four(self):
        R = past(54, "rounds")["cube"][-1][2]
        self.assertEqual(sum(r[1] for r in R if r[5] == 5), 576)
        self.assertEqual(sum(z for H, z, h, l, t, *_ in R if l == t < 2 * h + 1), 4456)
        self.assertEqual([H for H, z, h, l, t, k, *_ in R if k == 5], [6650, 7164])

    def test_trees(self):
        for h, i, w, c, L in past(54, "readers"):
            for mask, stop, d, pad, peak, cost, A, B, T, times in L:
                P = [p for j, p in enumerate(edit(i, w)) if mask >> j & 1]
                for code in (A, B):
                    v = max(code)
                    self.assertEqual(sum(1 << (v - x) for x in code), 1 << v)
                end = defaultdict(set)
                frequency = defaultdict(int)
                fees = []
                for a in range(6):
                    if not (h >> a & 1 or a == 5):
                        continue
                    for script in range(-1, 2 * (d + pad)):
                        path = ()
                        node = T
                        charge = 0
                        while node:
                            p, U = node
                            b = p >> a & 1
                            if script == 2 * len(path):
                                b ^= 1
                            if script == 2 * len(path) + 1:
                                b = 2
                            charge += A[P.index(p)] + B[b]
                            path += (b,)
                            node = U[b]
                        self.assertLessEqual(len(path), d)
                        if len(path) < d:
                            self.assertTrue(stop)
                            charge += A[-1]
                        frequency[len(path)] += 1
                        fees.append(charge)
                        end[path].add(a)
                self.assertEqual(dict(times), frequency)
                self.assertEqual((peak, cost), (max(fees), sum(fees)))
                V = compatibility(h)
                for X in end.values():
                    S = sum(1 << j for j in X)
                    if c:
                        self.assertTrue(
                            all(
                                r.bill(S, t)[0][0] <= (60 if S & h else 72)
                                for t in (0, 1)
                            )
                        )
                    else:
                        self.assertTrue(all(t[S] for t in V))

    def test_fronts(self):
        D = past(54, "readerfront")["fronts"]
        self.assertEqual(
            sum(g > 0 for *_, T in D for k, c, _, g in T if k == 2 and c), 20
        )
        R = past(54, "readers")
        for i, h, j, w, c, T in D:
            self.assertEqual(R[i][:4], [h, j, w, c])
            for kind, shared, P, g in T:
                pts = {
                    (d, a, b)
                    for _, s, d, p, a, b, *_ in R[i][-1]
                    if (kind == 2 or kind == s) and p == int(d == 5 and shared)
                }
                Z = {tuple(x[:3]) for x in P}
                self.assertTrue(Z <= pts)
                self.assertTrue(
                    all(any(all(v <= u for u, v in zip(x, y)) for y in Z) for x in pts)
                )
