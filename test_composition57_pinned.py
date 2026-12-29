from itertools import product
from unittest import TestCase

from composition.fiftyseven import names as n
from composition.fortyseven.common import past


class Exchange(TestCase):
    def test_blind(self):
        for size in (1, 2, 4, 6, 9, 15, 20, 32, 90, 144):
            G = n.Grid(size, 573456)
            T, _ = G.read()
            U = n.table_product(T)
            self.assertEqual(len(U), len(G.value) ** 2)
            for i, j in U:
                self.assertEqual(U[i, j], G.layer.get(G.value[i] * G.value[j]))
        X = past(57, "names")
        A, B, C, D, E = X["grids"]
        self.assertEqual(A["table_actions"], 1)
        self.assertIn([2, 3, 5], B["other_maps"][0][1])
        self.assertNotIn([3, 3, 6], B["other_maps"][0][1])
        self.assertEqual(C["other_maps"][0][1], [[2, 5, 7], [5, 2, 7]])
        self.assertEqual(D["other_maps"][0][1], [[4, 7, 11], [7, 4, 11]])
        self.assertEqual(E["other_maps"][0][1], [])
        self.assertEqual(X["truncated"]["symmetries"], 60480)

    def test_literal_probe(self):
        for z in past(57, "pinned"):
            p, q = z["p"], z["q"]
            self.assertEqual(len(z["prices"]["panel"]), p - 1)
            for a, b, cost, _, m, d, e in z["tests"]:
                self.assertEqual(cost, len(z["words"][m - 1]) - 1)
                for k, point in [(p, a), (q, b)]:
                    for x, y in product(range(1, k), repeat=2):
                        v, w = (x, y) if d == 1 else (y, x)
                        self.assertEqual(
                            (e * m * v - w) % k == 0, (a if k == p else b) * x % k == y
                        )
                    self.assertTrue(0 < point < k)

    def test_uniform(self):
        for z, costs in zip(
            past(57, "pinned"), [(6, 3), (12, 6), (94, 68)], strict=True
        ):
            D = z["prices"]
            self.assertEqual((D["fixed"], D["adaptive"]), costs)
            answers = [set(), set()]
            path = list(zip(D["negative"], D["positive"], strict=True))
            for i, k in enumerate([z["p"], z["q"]]):
                for u in range(1, k):
                    answers[i].add(tuple(v[i] == u for v in D["panel"]))
                    for pos, (v, w) in enumerate(path):
                        if v[i] == u:
                            L = [
                                j
                                for j in [0, 1]
                                if all(a[j] != v[j] for a, _ in path[:pos])
                            ]
                            if w is not None:
                                self.assertNotEqual(w[0] == v[0], w[1] == v[1])
                            else:
                                self.assertEqual(L, [i])
                            break
                    else:
                        self.assertEqual(i, 1)
            self.assertFalse(answers[0] & answers[1])
