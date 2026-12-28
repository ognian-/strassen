"""Recompute the suffix product without separating the two sides."""

import json
import unittest
from collections import Counter, deque
from itertools import product
from pathlib import Path

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/maskprice.json").read_text()
)


def legal(left, right):
    diff = [a ^ b for a, b in zip(left, right, strict=True)]
    return any(
        z.bit_count() == 2
        and all(
            (v == z and (left[i] & z) == (left[j] & z)) if j <= i <= k else not v
            for i, v in enumerate(diff)
        )
        for j, z in enumerate(diff)
        for k in range(j, len(diff))
    )


class TestTail(unittest.TestCase):
    def test_graph(self):
        for row in DATA[:2]:
            X, Y = row["terms"]
            S, T = X["suffixes"], Y["suffixes"]
            opt = [
                (i, j)
                for i, j in product(range(len(S)), range(len(T)))
                if X["extras"][i] + Y["extras"][j] <= 1
            ]
            goals = {
                (i, j): Y["extras"][j]
                for i, j in opt
                if all(y & ~x == 0 for x, y in zip(S[i], T[j], strict=True))
            }
            self.assertEqual(Counter(goals.values()), {0: 8, 1: 4})
            for a, b, m, q in row["prices"]:
                dist = {(a, b): 0}
                stack = deque(dist)
                while stack:
                    i, j = stack.popleft()
                    for u, v in opt:
                        if (u, v) in dist:
                            continue
                        if (u == i and legal(T[j], T[v])) or (
                            v == j and legal(S[i], S[u])
                        ):
                            dist[u, v] = dist[i, j] + 1
                            stack.append((u, v))
                for l in range(2):
                    self.assertEqual(
                        min(dist.get(t, 99) for t, z in goals.items() if z == l),
                        q[l][0],
                    )
                self.assertEqual([x[0] for x in q], [1, 1 + m])

    def test_prices(self):
        a, b, c, d = DATA
        self.assertEqual(a["terms"], b["terms"])
        self.assertEqual([a["prefixes"], b["prefixes"]], [82728, 42336])
        for r in (c, d):
            left, right = r["test"]
            self.assertEqual(left["cut33"], right["cut33"])
            self.assertEqual(left["ranks"][1], right["ranks"][1])
            self.assertNotEqual(
                left["distance"][1] - left["distance"][0],
                right["distance"][1] - right["distance"][0],
            )
            self.assertGreater(r["independent"], 0)
        for group in DATA:
            for test in group["test"]:
                for s in range(2):
                    self.assertEqual(
                        sum(len(x) for x, _ in test["paths"][s]), test["distance"][s]
                    )
                    for l, (chain, costs) in enumerate(test["paths"][s]):
                        self.assertEqual(costs[-1], int(l == s))
                        self.assertEqual(len(costs), len(chain) + 1)
                        self.assertLessEqual(max(costs), 1)
