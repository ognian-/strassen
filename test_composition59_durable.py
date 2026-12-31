import itertools
import json
import unittest
from collections import Counter
from pathlib import Path

from composition.fiftynine import durable as panel
from composition.fiftynine._durable_lanes import ray


class Durable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parent / "artifacts/campaign59/durable.json"
        cls.data = json.loads(path.read_text())
        cls.raw, cls.sig, cls.origin, cls.arrive = panel.pur.alphabets()
        data = panel.pur.past(54, "priorityclauses")
        masks = [panel.pur.expand(q, len(data["marks"])) for q in data["parts"]]
        cls.tapes = {k: panel.pur.letters(k, data, masks) for k in ("first", "recent")}

    def test_graph(self):
        proof = self.data["lanes"]
        self.assertEqual(proof["series_clip"], 9)
        for N, A, B, periods, res in proof["rays"]:
            self.assertEqual(ray(N, A, B, periods), res)
            if res:
                continue
            # Every tested vector with sufficiently large scale is negative.
            from itertools import product

            for t in product((10**3, 10**4), repeat=len(periods)):
                n, a, b = [
                    k + sum(x * y for x, y in zip(v, t, strict=True))
                    for k, v in zip((N, A, B), zip(*periods), strict=True)
                ]
                if n > 1000:
                    self.assertLess(n * a + b, 0)
        for row in proof["lanes"]:
            n = row["N"]
            self.assertEqual(row["late"], [[0], [1]])
            self.assertEqual(
                row["mixed"],
                ([[0], [0, 1, 2]] if n == 2 else [[2], [1, 2]]) + [[1], [1]],
            )
            self.assertEqual(
                row["tie"],
                [
                    [[1, 2] if j == k else [1] if j > k else [2] for k in range(6)]
                    for j in range(6)
                ],
            )

    def test_priorities(self):
        values = {"seed": 96, "middle_34": 60, "middle_68": 73, "raw": 65}
        for key, (price, T) in self.data["orders"].items():
            self.assertEqual(price, values[key])
            self.assertEqual(price, sum(k for i, k, t in T))
            self.assertEqual(Counter(i for i, k, t in T), {i: 4 for i in range(6)})
            for s, (i, c, t) in enumerate(T):
                self.assertEqual(
                    c, len(panel.pur.swaps(self.origin[s % 9], self.raw[t]))
                )
                if key in ("raw", "middle_34"):
                    a, b, d = panel.LETTERS[i]
                    self.assertEqual(self.sig[t], a)
                    self.assertIn((d, b), self.arrive)

    def test_repeated(self):
        _E, L = self.tapes["recent"]
        F = tuple(L[t] for t in panel.LETTERS)
        U = panel.pur.union(F)
        self.assertEqual(len(panel.hits(list(F) * 4, 4)), 24)
        self.assertEqual(self.data["repeated"][0], 56)
        for r, tags, counts in self.data["repeated"][1]:
            self.assertEqual(counts, [24, 4, 2, 3])
            T = [L[tuple(t)] for t in tags]
            self.assertTrue(all(panel.pur.private(tuple(x & ~U for x in T))))
            self.assertTrue(panel.pur.private(F)[r] & ~T[0])
            self.assertTrue(all((s, m) in self.arrive for _, m, s in tags))
            H = list(F) * 4
            H[r] = T[0]
            self.assertEqual(len(panel.hits(H, 3)), 4)
            # Retire the latest arrival twice, versus always retiring a
            # previously untouched group. Every outsider is checked literally.
            for j in (r, (r + 1) % 6):
                G = H.copy()
                G[j] = T[1]
                self.assertEqual(len(panel.hits(G, 2)), 1 if j == r else 2)
                for k in (j, (r + 2) % 6):
                    O = G.copy()
                    O[k] = T[2]
                    self.assertEqual(
                        len(panel.hits(O, 1)), 1 + int(j != r) + int(k != j)
                    )

    def test_seed(self):
        E, _L = self.tapes["first"]
        K = list(E)
        base = [450, 486, 560, 576, 702, 774]
        F = [K[t] for t in base]
        G = [x for t in F for x in (t,) * 4]
        G[8] = G[9] = K[559]
        self.assertEqual(len(panel.hits(G, 4)), 24)
        wanted = Counter(self.sig[t] for i, v, t in self.data["orders"]["seed"][1])
        self.assertEqual(Counter(E[v][0][0] for v in G), wanted)
        self.assertTrue(all((E[v][0][2], E[v][0][1]) in self.arrive for v in G))
        outside = next(x for x in K if x & ~panel.pur.union(G))
        for i in range(24):
            H = G.copy()
            H[i] = F[int(i < 4)]
            self.assertGreaterEqual(len(panel.hits(H, 3)), 3)
            for j in range(24):
                W = H.copy()
                for x in (F[0], F[1], F[2]):
                    W[j] = x
                    if len(panel.hits(W, 2)) >= 2:
                        break
                self.assertGreaterEqual(len(panel.hits(W, 2)), 2)
                self.assertTrue(outside & ~panel.pur.union(W))

    def test_split(self):
        for mode, size in (("first", 50), ("recent", 152)):
            self.assertEqual(
                self.data[mode]["summary"],
                [size, [[1, 0, 41], [2, 5, 22], [3, 5, 9], [4, 5, 2]]],
            )
            self.assertFalse(self.data[mode]["crossed"])

    def test_seed_static(self):
        for mode in ("first", "recent"):
            E, _L = self.tapes[mode]
            K = list(E)
            G = [K[t] for t in (450, 486, 562, 576, 702, 774) for _ in range(4)]
            G[8:12] = K[559:563]
            wanted = Counter(self.sig[t] for i, v, t in self.data["orders"]["seed"][1])
            self.assertEqual(Counter(E[v][0][0] for v in G), wanted)
            self.assertTrue(all((E[v][0][2], E[v][0][1]) in self.arrive for v in G))
            self.assertEqual(
                [len(panel.hits(G, k)) for k in (4, 3, 2, 1)], [24, 3, 2, 1]
            )

    def test_first_turn_bill(self):
        E, L = self.tapes["recent"]
        F = tuple(L[t] for t in panel.LETTERS)
        U = panel.pur.union(F)
        P = panel.pur.private(F)
        available = [
            (r, x)
            for x, tags in E.items()
            if x & ~U
            for a, b, s in tags
            if (s, b) in self.arrive
            for r, h in enumerate(self.sig)
            if h == a
        ]
        for key, bill in (("middle_34", 2), ("raw", 1)):
            fees = []
            for g, _, u in {tuple(t) for t in self.data["orders"][key][1]}:
                candidates = (
                    (len(panel.pur.swaps(self.raw[u], self.raw[r])), r, x)
                    for r, x in available
                    if P[g] & ~x
                )
                v, _r, x = min(candidates)
                fees.append(v)
                W = list(F) * 4
                W[g] = x
                self.assertEqual(len(panel.hits(W, 3)), 4)
                self.assertEqual(len(panel.hits(W, 2)), 1)
                self.assertEqual(len(panel.hits(W, 1)), 1)
            self.assertEqual(max(fees), bill)

    def test_chain_certificate(self):
        pur = panel.pur
        rows = (
            pur.Path(pur.__file__).parent.parent / "fiftysix/_privatepanels.txt"
        ).read_text()
        for mode, (E, L) in self.tapes.items():
            K = list(E)
            D = K[558:563] + K[576:580]
            splits = pulse = 0
            for line in rows.splitlines():
                task, *indices = line.split()
                if mode != task:
                    continue
                F = tuple(K[int(t)] for t in indices)
                P = pur.private(F)
                U, Z = pur.union(F), pur.union(P)
                for j, p in enumerate(P):
                    # Every b must be among the old split letters.
                    for b in D:
                        if (
                            not (b & p and p & ~b)
                            or b & ~U
                            or any(r != p and not r & ~b for r in P)
                        ):
                            continue
                        R = p & ~b
                        splits += 1
                        H = [x for x in K if x & R and p & b & ~x]
                        pulse += bool(H)
                        self.assertTrue(all(not R & ~x for x in H))
                        # Any possible second group has a weak representative
                        # among D and every common witness remains unspoiled.
                        for i, q in enumerate(P):
                            if i == j or not any(y & Z == q and not y & ~U for y in D):
                                continue
                            potential = [
                                x
                                for x in H
                                if not x & ~U
                                and q & x & ~b
                                and all(
                                    h & ~(x | b)
                                    for k, h in enumerate(P)
                                    if k not in (i, j)
                                )
                            ]
                            self.assertFalse(potential)
            self.assertEqual((splits, pulse), (74, 0 if mode == "first" else 60))

    def test_nested_middle(self):
        E, _L = self.tapes["recent"]
        K = list(E)
        W = [K[t] for t in (450, 486, 562, 576, 702, 774) for _ in range(4)]
        W[8:12] = K[559:563]
        U = panel.pur.union(W)
        for i in range(24):
            y = (162, 324, 18, 18, 455, 108)[i // 4]
            G = W.copy()
            G[i] = K[y]
            self.assertTrue(G[i] & ~U)
            self.assertGreaterEqual(len(panel.hits(G, 3)), 4)
            self.assertIn((E[K[y]][0][2], E[K[y]][0][1]), self.arrive)
            for j in range(24):
                H = G.copy()
                H[j] = W[0]
                self.assertGreaterEqual(len(panel.hits(H, 2)), 2)
                # If i survives, its outside mark is still private. On loss
                # of i the replacement brings back that mark. Other arrivals
                # are original letters, so either rule gives a singleton.
                self.assertTrue(K[y] & ~panel.pur.union(H[:i] + H[i + 1 :]))

    def test_seed_outside(self):
        E, _L = self.tapes["first"]
        K = list(E)
        W = [K[t] for t in (450, 486, 562, 576, 702, 774) for _ in range(4)]
        W[8:12] = K[559:563]
        U = panel.pur.union(W)
        X = {x & ~U: x for x in K if x & ~U}
        T = next(
            (
                (x, y, z)
                for x in X
                for y in X
                if y & ~x and x & ~y
                for z in X
                if x & ~(y | z) and y & ~(x | z) and z & ~(x | y)
            ),
            None,
        )
        self.assertIsNotNone(T, len(X))
        for i in range(24):
            G = W.copy()
            G[i] = X[T[0]]
            self.assertGreaterEqual(len(panel.hits(G, 3)), 3)
        self.assertTrue(all((E[X[v]][0][2], E[X[v]][0][1]) in self.arrive for v in T))

    def test_static_five(self):
        for mode, (E, _) in self.tapes.items():
            K = list(E)
            G = [K[t] for t in (450, 486, 563, 576, 702, 774) for _ in range(5)]
            G[10:15] = K[559:564]
            self.assertTrue(all((E[g][0][2], E[g][0][1]) in self.arrive for g in G))
            self.assertEqual(
                [len(panel.hits(G, k)) for k in (5, 4, 3, 2, 1)], [30, 4, 3, 2, 1]
            )
            if mode == "recent":
                U = panel.pur.union(G)
                for i in range(0, 30, 5):
                    a = G[:i] + G[i + 5 :]
                    common = panel.pur.union(G) & ~panel.pur.union(a)
                    for w in G[i : i + 5]:
                        common &= w
                    self.assertTrue(
                        any(
                            x & ~U
                            and common & ~x
                            and (E[x][0][2], E[x][0][1]) in self.arrive
                            for x in K
                        )
                    )

    def test_ten_steps(self):
        pur = panel.pur
        triples = (
            (180, 809, 845),
            (359, 617, 845),
            (18, 809, 845),
            (18, 809, 845),
            (827, 617, 809),
            (126, 809, 845),
        )
        for mode, (E, _) in self.tapes.items():
            K = list(E)
            G = [K[i] for i in (450, 486, 563, 576, 702, 774)]
            chain = K[559:564]
            G[2] = pur.union(chain)
            U = pur.union(G)
            P = pur.private(tuple(G))
            self.assertTrue(all(P))
            R = P[2] & ~chain[0]
            Q = [x & R for x in chain]
            self.assertEqual([x.bit_count() for x in Q], list(range(5)))
            self.assertTrue(all(a & b == a for a, b in itertools.pairwise(Q)))
            self.assertTrue(P[2] & ~R)
            self.assertTrue(all((P[2] & ~R) & ~x == 0 for x in chain))
            for i, ids in enumerate(triples):
                outside = [K[t] for t in ids]
                self.assertTrue(all(pur.private(tuple(x & ~U for x in outside))))
                self.assertTrue(all(x & R == R for x in outside))
                self.assertTrue(
                    all((E[x][0][2], E[x][0][1]) in self.arrive for x in outside)
                )
                if mode == "recent":
                    self.assertTrue(P[i] & ~outside[0])
            self.assertTrue(
                all(
                    (E[x][0][2], E[x][0][1]) in self.arrive
                    for x in chain + G[:2] + G[3:]
                )
            )
        from itertools import product

        # All surviving partial profiles. A neutral replacement suffices on
        # an exact hit and one outsider covers each one-unit deficit.
        for g in product(range(3), repeat=5):
            for u in range(6):
                hits = [u + sum(g[:i]) for i in range(6)]
                for t in range(max(u + 1, 2), min(9, 10 - u, hits[-1] + 1)):
                    if t not in hits:
                        self.assertIn(t - 1, hits[:-1])
                        self.assertLess(u, 5)
