"""Verify synchronized edit scripts against small literal languages and the draw."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.fiftyfour._excess import Near
from composition.fiftysix import crosscuts as c
from composition.fiftysix import maskprice as m
from composition.fiftythree._cut import check, source

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/crosscuts.json").read_text()
)


class TestScripts(unittest.TestCase):
    def test_two(self):
        A = Near((1, []))
        V = list(product([1, 2], repeat=3))
        ids = []
        for w in V:
            u = 1
            for x in reversed(w):
                u = A.record(((x, u),))
            ids.append(u)
        union = c.unions(A)
        q = union(frozenset(ids))
        U, D = c.analyze(A, [q, q, q], A, q, 0)
        pairs = {tuple(m.word(U, D, j)) for j in range(U.sizes[D])}
        target = {
            tuple(zip(x, y, strict=True))
            for x, r, y in product(V, repeat=3)
            if m.one(x, r) and m.one(r, y)
        }
        self.assertEqual(pairs, target)
        self.assertNotIn(tuple(zip(V[2], V[5], strict=True)), target)

    def test_replays(self):
        S, P = list(source())[2][2:]
        p = P[1]
        for group in DATA["groups"]:
            X, Y = [list(x) for x in zip(*group["example"], strict=True)]
            self.assertEqual(check(S, 0, p, X), 29)
            self.assertEqual(check(S, 1, p, Y), 21)
            steps, bills = group["replay"]
            for j, (a, b, x, y) in enumerate(steps):
                for i in range(a, b + 1):
                    self.assertTrue(Y[i] & x and not Y[i] & y)
                    Y[i] ^= x | y
                self.assertEqual(check(S, 1, p, Y) - 21, bills[j + 1])
            self.assertTrue(all(y & ~x == 0 for x, y in zip(X, Y, strict=True)))
            self.assertEqual(group["size"], group["prep"][-1])
            self.assertEqual(len(group["prep"]), 11)
        self.assertEqual(sum(r["size"] for r in DATA["groups"]), 523560960)
        self.assertEqual(sum(r["prep"][0] for r in DATA["groups"]), 1895040)
