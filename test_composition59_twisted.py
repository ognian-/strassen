"""Checks by chamber actions, literal compositions and coefficient indistinguishability."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.fiftynine.twisted import H, Q, S, T, V, original


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign59/twisted.json").read_text()
        )
        cls.G, cls.P, *_ = original()

    def test_orders(self):
        G = self.G
        # The central extension is a quotient of <s,t,h | s²=t⁴=(st)⁴=1, t²=h central>.
        # Check each normal form against the saved 16 labels.
        r = G[S][T]
        powers = [0, r, G[r][r], G[G[r][r]][r]]
        self.assertEqual(G[powers[-1]][r], 0)
        self.assertEqual(G[T][T], H)
        self.assertEqual(G[S][S], 0)
        self.assertEqual(
            {G[G[x][y]][z] for x, y, z in product(powers, (0, S), (0, H))}, set(Q)
        )
        # Permuting the lift of either letter by h cannot turn t into an involution.
        self.assertEqual({G[t][t] for t in (T, G[T][H])}, {H})
        self.assertEqual(self.data["historical"]["extensions"]["real"], 0)
        self.assertEqual(self.data["split"]["extensions"]["real"], 4)
        self.assertEqual(
            self.data["historical"]["extensions"]["fields"],
            [[5, [2, 3], 4], [7, [], 0]],
        )

    def test_arrow_relations(self):
        # No cycle-graph reduction here. Evaluate the projected twisted relation
        # directly and exhibit generators for all loop identifications and doublings.
        G, P = self.G, self.P
        m = self.data["historical"]
        lifts = m["transport"]["minimum"]["chosen"]
        seen = set()
        for i, j, g, k in product(V, V, Q, Q):
            if P[k][j] != i:
                continue
            if P[g][i] != j:
                self.assertNotEqual(P[G[g][k]][j], j)
                continue
            a = G[g][k]
            self.assertEqual(G[k][g], a)
            self.assertIn(a, (0, H))
            sign = int(G[g][lifts[i]] != lifts[j])
            seen.add((i, j, a, sign))
        self.assertEqual(len(seen), 8 * 8 * 2 * 2)
        self.assertEqual(m["ordinary"]["free"], 2)
        self.assertEqual(m["twisted"]["twos"], 2)
        self.assertEqual(self.data["split"]["twisted"], m["twisted"])
        self.assertEqual(self.data["bare"]["units"], 63)
        self.assertEqual(m["one_sided_changes"], 16**2)

    def test_automata(self):
        G, P = self.G, self.P
        m = self.data["historical"]
        self.assertEqual(m["transport"]["histogram"], [[2, 12], [4, 20], [8, 96]])
        self.assertEqual(m["transport"]["initial"], 4)
        self.assertEqual(self.data["split"]["transport"]["initial"], 1)

        # Reconstruct each signed action directly from the first two matrices.
        def step(v, a):
            return a[v - 1] if v > 0 else -a[-v - 1]

        cases = m["actions"]
        self.assertEqual(sum(r[-1] for r in cases), 4)
        for lifts, state, s, t, commute in cases:
            self.assertEqual(step(step(1, t), t), -1)
            self.assertEqual(
                step(step(1, t), s), step(step(1, s), t) * (1 if commute else -1)
            )
            table = {0: 1}
            todo = [0]
            for x in todo:
                for g, a in ((S, s), (T, t)):
                    y = G[g][x]
                    if y not in table:
                        todo.append(y)
                        table[y] = step(table[x], a)
                    self.assertEqual(table[y], step(table[x], a))
            self.assertEqual(len(table), 16)
            for x in Q:
                i = P[x][0]
                self.assertEqual(
                    table[x], (1 + state[i]) * (1 if lifts[i] == x else -1)
                )

    def test_hidden_coefficient(self):
        D = self.data["cycles"]
        self.assertEqual(D["fixed"], 9)
        self.assertEqual(D["swaps"], 36)
        for k, *prices in D["kernel_sizes"]:
            n = 1 << k
            # At equal precision one signed comparison misses the order-two pair,
            # and the cycle trace misses a larger subgroup. Check a hostile pair
            # at each precision, then use an independent inverse at extra precision.
            t = n // 2
            self.assertEqual((t - (-t)) % n, 0)
            for x, y in product(range(n), repeat=2):
                a = x + y
                b = 81 * x + 9 * y
                c = 9 * x + 81 * y
                high = 8 * n
                self.assertEqual((81 * a - b) % high // 8 * pow(9, -1, n) % n, y)
                self.assertEqual(
                    (81 * c - 9 * b) % (16 * n) // 16 * pow(405, -1, n) % n, y
                )
            self.assertEqual(prices, [2, min(n, 8), min(n, 16), 1, n])

    def test_motion(self):
        G, P = self.G, self.P
        cases = self.data["historical"]["actions"]
        for seq in ((T, S, T, S), (S, T, S, T)):
            summaries = {}
            for n, (lifts, states, s, t, commute) in enumerate(cases):
                for i in V:
                    # No state labels supplied. Read each of the four physical arrows.
                    j = i
                    observed = []
                    for g in seq:
                        observed.append(int(G[g][lifts[j]] != lifts[P[g][j]]))
                        j = P[g][j]
                    self.assertEqual(states[j], states[i])
                    self.assertEqual(j, P[3][i])
                    self.assertEqual(sum(observed) % 2, int(commute))
                    suffix = tuple(int(G[g][lifts[j]] != lifts[P[g][j]]) for g in Q)
                    key = tuple(observed)
                    if key not in summaries:
                        summaries[key] = (suffix, set())
                    prediction, pairs = summaries[key]
                    self.assertEqual(suffix, prediction)
                    pairs.add((n, states[i]))
            self.assertEqual(len(summaries), 12)
            for _, pairs in summaries.values():
                self.assertEqual(len(pairs), 2)
                self.assertEqual({i for _, i in pairs}, {0, 1})
