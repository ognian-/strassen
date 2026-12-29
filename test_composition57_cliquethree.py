from itertools import combinations, product
from unittest import TestCase

import numpy as np

from composition.fiftyfour.wirefive import bank
from composition.fiftyfour.wireminimal import rank
from composition.fiftyseven._triface import envelope, greedy, predicted, triangle
from composition.fiftyseven.cliquethree import triangles
from composition.fortyseven.common import past


def brute(k, parts):
    classes = [1] * k + list(parts)
    n = sum(classes)
    best = [0] * (2 + n + sum(x * y for x, y in combinations(classes, 2)))
    for v in product(*(range(i + 1) for i in classes)):
        letters = [i for i, t in enumerate(v) for _ in range(t)]
        m = len(letters)
        E = [(i, j) for i, j in combinations(range(m), 2) if letters[i] != letters[j]]
        masks = []
        for r in range(3, len(classes) + 1):
            for U in combinations(range(m), r):
                if len({letters[j] for j in U}) == r:
                    masks.append(sum(1 << E.index(z) for z in combinations(U, 2)))
        for p in range(1 << len(E)):
            cost = 1 + m + p.bit_count()
            best[cost] = max(best[cost], cost + sum((p & z) == z for z in masks))
    return best


class Cliques(TestCase):
    def test_graph(self):
        for k, s in [(0, (2, 2, 2)), (1, (1, 1, 2)), (2, (0, 1, 2)), (3, (0, 0, 2))]:
            self.assertEqual(envelope(k, s), brute(k, s))
            self.assertEqual(brute(k, s), predicted(k, s))
        order = greedy((1, 1, 2))[1]
        self.assertEqual(triangles(order[:3]), 1)
        self.assertEqual(triangles([order[i] for i in [0, 1, 3]]), 0)

    def test_larger(self):
        for s in [(1, 6, 9), (3, 6, 8), (2, 5, 12)]:
            self.assertEqual(triangle(*s)[0], greedy(s)[0])
            self.assertEqual(envelope(4, s), predicted(4, s))
        r = past(57, "cliquethree")
        self.assertEqual(len(r["mixed"]), 56)
        self.assertEqual(sum(len(x["maxima"]) for x in r["ranks"]), 9688)
        x = next(x for x in r["ranks"] if x["parts"] == [3, 3, 3] and x["binary"] == 3)
        self.assertEqual((x["size"], x["rank"], x["last"], x["gap"]), (512, 70, 22, 48))
        self.assertEqual(min(6 * i - r["control"][i] for i in range(7, 54)), 34)

    def test_masks(self):
        r = past(57, "threeread")
        self.assertEqual(r["price"]["first"]["loads"], [70] * 7 + [22])
        for i, t in enumerate(r["groups"]):
            X, A = bank(t["shape"])
            for p in t["batches"]:
                q = p.get("rest", p)
                items = [w for L in q["lists"] for w in L]
                self.assertTrue(all(rank(A[:, L]) == len(L) for L in q["lists"]))
                if i == 0:
                    S = p["labels"]
                    self.assertEqual(len(S), 22)
                    g = (
                        sum(
                            np.array(a)[v]
                            for a, v in zip(p["coeff"], X[S].T, strict=True)
                        )
                        - p["offset"]
                    )
                    self.assertFalse((g % 7).any())
                    self.assertEqual(rank(A[:, S]), 21)
                    self.assertEqual(rank(np.vstack([A[:, S], g // 7])), 22)
                    self.assertTrue(
                        all(rank(A[:, S[:j] + S[j + 1 : 18]]) == 17 for j in range(18))
                    )
                    items += S
                self.assertEqual(sorted(items), list(range(len(X))))
