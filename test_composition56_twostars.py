"""Erased integer channels. Leaf decoding with one row literally absent."""

import unittest
from collections import defaultdict

from composition.fiftyfour._clauses import unpack_words
from composition.fiftysix import twostars as t
from composition.fortyseven.common import past


def decode(E, lost):
    charges = defaultdict(int)
    vertices = defaultdict(dict)
    target = {}
    for i, (u, v) in enumerate(E):
        target[i] = ((i * 1709 + 11) % 177) - 81
        for sign, x in ((-1, u), (1, v)):
            if x != lost:
                charges[x] += sign * target[i]
                vertices[x][i] = sign
    pending = [v for v, L in vertices.items() if len(L) == 1]
    result = {}
    while pending:
        v = pending.pop()
        if not vertices[v]:
            continue
        i, j = vertices[v].popitem()
        result[i] = charges[v] * j
        u, w = E[i]
        p = u if u != v else w
        if p != lost:
            charges[p] -= vertices[p].pop(i) * result[i]
            if len(vertices[p]) == 1:
                pending.append(p)
    return result == target


def component(E, x):
    seen = {x}
    todo = [x]
    while todo:
        v = todo.pop()
        for u, w in E:
            if v in (u, w):
                y = w if v == u else u
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
    return seen


class Stars(unittest.TestCase):
    def test_change(self):
        for r in (1, 3, 7):
            m = 2 * r
            for v in (False, True):
                parents = []
                for x in (0, 1):
                    edge = [
                        t.sender(i, j, r, v)
                        for i in range(x, x + m + 1)
                        for j in range(m + 1)
                        if i in (x, x + m) or j in (0, m)
                    ]
                    group = component(edge, 2 * (m + 1))
                    self.assertEqual(len(group), 2 * m + 1)
                    parents.append(0 in group)
                self.assertEqual(parents, [True, not v])

    def test_loss(self):
        for r in (1, 2, 4, 9):
            for v in (False, True):
                for x, y in [(-1, -16), (23, 19), (-14, 28)]:
                    edge = [
                        t.sender(i, j, r, v)
                        for i in range(x - r, x + r + 1)
                        for j in range(y - r, y + r + 1)
                        if max(abs(i - x), abs(j - y)) == r
                    ]
                    for lost in range(8 * r + 2):
                        self.assertTrue(decode(edge, lost))

    def test_hidden(self):
        rows = t.menus()
        for record in past(56, "twostars")["concealed"]:
            m = record["length"]
            A = {
                x & 32767: (x >> 15 & 2047, x >> 26)
                for x in unpack_words(past(56, "threebanks")["readers"][m - 1][-1], 5)
            }
            self.assertEqual(len(A), record["columns"])
            for F in sorted(rows[m], key=len, reverse=True)[:21]:
                E = [A[x] for x in F]
                for lost in {0, record["vertices"] - 1, *E[0], *E[-1]}:
                    self.assertTrue(decode(E, lost))

    def test_cycle(self):
        with self.assertRaises(AssertionError):
            t.verify([{0: (0, 3), 1: (0, 2), 2: (1, 3), 3: (1, 2)}], 6)
