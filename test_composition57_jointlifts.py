"""Independent checks for the assignment formula and signed common seeds."""

from itertools import combinations, permutations
import unittest

from composition.fiftyseven import jointlifts as j


class JointAnalysis(unittest.TestCase):
    def test_components(self):
        for p in (2, 3, 4):
            possibilities = list(permutations(range(p)))
            for x, y in combinations(possibilities, 2):
                graph = [set([a]) for a in range(p)]
                for a, b in zip(x, y, strict=True):
                    for u in graph[a] | graph[b]:
                        graph[u] = graph[a] | graph[b]
                cost = len({min(v) for v in graph})
                W, rec = j.seed(p, [j.assignment(p, u) for u in [x, y]])
                self.assertEqual(rec["relative"], cost)
                self.assertEqual(len(W), 1 << (2 * p - cost))

    def test_bad_match_repair(self):
        # The all-ones vector is the only permitted matching kernel.
        for words in [(7, 28, 1), (7, 25, 4), (7, 56, 1)]:
            T = j.span([*words, 63])
            match, steps = j.matching(3, T)
            costs = [len({j.pair(x, z) for x in T}) for z in permutations(range(3))]
            self.assertEqual(max(costs), len(T) // 2)
            self.assertEqual(1 << len(steps), max(costs) // costs[0])
            self.assertEqual([x for x in sorted(T) if not j.pair(x, match)], [0, 63])

    def test_unrelated_sign_and_ambiguous_assignments(self):
        a, b, c = [j.assignment(3, u) for u in [[0, 1], [1, 0], [0, 2]]]
        self.assertEqual(j.verify(3, [a, b])["prices"], [64, 64])
        self.assertEqual(j.verify(3, [a, c])["prices"], [32, 64])
        with self.assertRaises(AssertionError):
            j.seed(3, [a, [[3, 0, 0, 0, 0, 0], c[1]]])

    def test_constant_complement(self):
        a = [[(1, 0, 0, 0), (2, 1, 1, 1)]]
        self.assertEqual(j.verify(2, a)["prices"], [32, 32])


if __name__ == "__main__":
    unittest.main()
