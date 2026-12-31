"""Independent first exterior incidences and their physical observations."""

import json
from collections import Counter
from itertools import combinations
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine.loops import ledger, o
from composition.fiftyseven._outstock import combine, params, s


class TestPair(TestCase):
    def test_splits(self):
        D = json.loads((ARCHIVE / "anypair.json").read_text())
        (I, P, T), _, S, _ = params()
        B = set(I) | set(P) | S | {x for row in T for x in row[1:]}
        col = {s.column(x) for x in B}
        words = set()
        for x, y in combinations(sorted(B - set(P)), 2):
            u = combine(x, y, 1)
            if u is not None:
                words.add((x, y, u))
        # Recover a missing operand by subtraction from each old result.
        for u in S:
            for j in range(3):
                free = u & (s.NEG - 1) & ~(127 << (7 * j))
                for k in range(162):
                    x = free | ((k % 81) << (7 * j)) | (s.NEG * (k // 81))
                    y = combine(u, x, -1)
                    if y is not None and x < y and x not in P and y not in P:
                        words.add((x, y, u))

        def key(x):
            if x in B:
                return 0, x
            if s.column(x) in col:
                return 1, s.column(x)
            return 2, 0

        def term(t):
            a, b, u = t
            self.assertEqual(combine(a, b, 1), u)
            self.assertEqual(len({s.column(x) for x in t}), 3)
            return (*sorted([key(a), key(b)]), key(u))

        size = Counter(len(set(w) - S) for w in words)
        self.assertEqual(size, dict(D["size"]))
        extra = Counter(term(w) for w in words if len(set(w) - S) >= 2)
        self.assertEqual(len(extra), 753)
        self.assertEqual(extra, {term(t): n for t, n in D["families"]})

    def test_graph(self):
        W = json.loads((ARCHIVE / "anypair.json").read_text())["trial"]
        self.assertEqual(W[0], ["graph", 281728, 1098737, 162501, 821, 1])
        self.assertEqual(len(set(W[1][1:])), 821)
        self.assertEqual(W[-2:], [["visited", 516155, 834326, 1], ["paired", 0, 0]])
        self.assertFalse(any(q[0] == "ceiling" for q in W))

    def test_tape(self):
        S, _, (P, _), raw = o.jobs()
        self.assertEqual(len(P), 130)
        self.assertEqual(
            o.s.history(*S, P)["terminal"],
            o.s.history(*S, o.s.source()[538])["terminal"],
        )
        self.assertFalse(ledger(list(map(int, raw.splitlines()[-2].split()))[1:]))
        self.assertEqual(
            json.loads((ARCHIVE / "tariff538.json").read_text())["control"],
            [130, 31, 2],
        )

    def test_returned_registers(self):
        D = json.loads((ARCHIVE / "forty.json").read_text())
        A = json.loads((ARCHIVE / "anypair.json").read_text())
        (I, P, T), pairs, (paid, _), _ = o.jobs()
        pairs += [v for v, _ in A["families"]]
        self.assertEqual(D["size"], ["expanded", 1343124, 5473805])
        self.assertEqual(D["new"][3] - 162501 - D["old"][3], 40)
        self.assertEqual(len(D["traces"]), 40)
        self.assertEqual(sum(r[3] == 0 for r in D["traces"]), 3)
        ends = set()
        for _, _, date, reg, returns, n, *w in D["traces"]:
            self.assertEqual((date, returns, len(w)), (6, 0, 2 * n))
            self.assertGreater(max(map(abs, w[1::2])), 630)
            live, loans, count, pos = set(I), Counter(), Counter(), 0

            def step(q, run):
                a, b = map(set, s.sides(q))
                possible = a <= live and len(set(map(s.column, (live - a) | b))) == len(
                    live - a
                ) + len(b)
                if possible and run:
                    live.difference_update(a)
                    live.update(b)
                return possible

            for j in range(n + 1):
                while pos < len(T) and step(T[pos], True):
                    pos += 1
                if j == n:
                    break
                k, e = w[2 * j : 2 * j + 2]
                self.assertEqual(k, pos)
                _, *q = o.decode(pairs, k, e)
                x, y, u = pairs[abs(e)]
                self.assertFalse(set(P) & {x, y})
                if j == 0:
                    self.assertEqual([k, *q], list(paid[0]))
                if e > 0:
                    need = set(s.sides(T[pos])[0])
                    self.assertFalse({x, y} & need)
                    self.assertEqual(need <= live, j == 0)
                    self.assertFalse(loans[x] or loans[y])
                    loans[u] += 1
                else:
                    self.assertGreater(loans[u], 0)
                    loans[u] -= 1
                self.assertTrue(step(q, True))
                if abs(e) > 310:
                    count[abs(e)] += 1 if e > 0 else -1
                    if not count[abs(e)]:
                        del count[abs(e)]
                    self.assertLessEqual(len(count), 1)
            self.assertEqual((pos, next(iter(count), 0)), (date, reg))
            ends.add(
                (
                    tuple(sorted(live)),
                    tuple(sorted(loans.elements())),
                    tuple(count.items()),
                )
            )
        self.assertEqual(len(ends), 40)
