"""LXII. Physical replay after an inventory message and its loss."""

import unittest
from itertools import combinations, pairwise

from composition.fiftyseven.rightsets import read
from composition.sixty.sphere import signature, sphere
from composition.sixtytwo import issued_hints as hints


class Issued(unittest.TestCase):
    def test_links(self):
        D = read("issued_hints", 62)
        adj = sphere()[0]
        self.assertEqual(D["projection"][1], [[0, 56], [1, 42]])
        for i, count, potential in D["projection"][0]:
            self.assertEqual(sum(m for d, m in count), 112)
            self.assertEqual(potential, 0)
            G = {r: adj[r] & adj[i] for r in adj[i]}
            seen = {min(G): 0}
            queue = list(seen)
            for x in queue:
                self.assertEqual(len(G[x]), 3)
                for y in G[x]:
                    if y not in seen:
                        queue.append(y)
                        seen[y] = 1 - seen[x]
                    self.assertNotEqual(seen[x], seen[y])
            self.assertEqual(len(seen), 14)
            self.assertTrue(all(len(G[a] & G[b]) <= 1 for a, b in combinations(G, 2)))
            self.assertEqual(len(hints.link_paths(adj, i)), 28)

    def test_inventory(self):
        D = read("issued_hints", 62)
        adj, _, _, _, E, _, _, _, z = sphere()
        installed = read("issued_final", 61)["result"]["improved"]["paths"]
        self.assertEqual(
            D["prefixes"], [28 * k for k in range(13)] + [398, 458, 522, 588, 656]
        )
        self.assertEqual(
            D["prefixes"], [sum(map(len, installed[:k])) for k in range(18)]
        )
        self.assertEqual(D["forced"], {"0": [2, 12], "1": [2, 4], "2": [1, 6]})
        self.assertEqual(D["misses"], [[1, 6], [10, 11], [12, 14]])
        self.assertEqual(len(D["exchange"]), 24)
        self.assertEqual(D["exchange"][0], [1, 5])
        self.assertEqual(
            [r[-1] for r in D["proof"]], [[[10, 64]], [[10, 48], [11, 96]]]
        )
        self.assertEqual(len(D["rows"]), 105)
        maxima = [0] * 3
        for i, j, all_tails in D["rows"]:
            X = z[i] | z[j]
            n = 14 if i in adj[j] else 16
            running = 999
            for k, tail in enumerate(all_tails):
                if tail:
                    W = installed[:12] + [D["chosen"][k]] + tail
                    self.assertLessEqual(len(W), 17)
                    for w in W:
                        self.assertFalse(set(w) & {i, j})
                        self.assertTrue(
                            all(a in adj[b] for a, b in pairwise(w + w[:1]))
                        )
                    S = [signature(w, E) & X for w in W]
                    if n == 16:
                        self.assertEqual(hints.xors(S), 0)
                        self.assertEqual(len(hints.basis(S[:16])), 16)
                    else:
                        for h in range(len(S)):
                            self.assertEqual(len(hints.basis(S[:h] + S[h + 1 :])), 14)
                    running = min(running, sum(map(len, W)))
                maxima[k] = max(maxima[k], running)
            if [i, j] in D["exchange"]:
                self.assertTrue(all(all_tails))
                self.assertEqual(len({signature(w, E) & X for w in D["chosen"]}), 3)
        self.assertEqual(maxima, [393, 390, 388])

    def test_damaged_hint(self):
        for d, C in ((3, [0, 28, 19]), (2, [0, 3, 5])):
            self.assertEqual(min((a ^ b).bit_count() for a, b in combinations(C, 2)), d)
            self.assertFalse(
                any(
                    min(a.bit_count(), b.bit_count(), (a ^ b).bit_count()) >= d
                    for a, b in combinations(
                        range(1 << (C[1].bit_length() if d == 2 else 4)), 2
                    )
                )
            )

    def test_pair_reopening(self):
        D = read("issued_pairs", 62)
        self.assertEqual((D["size"], D["candidates"]), (16844, 360))
        self.assertEqual(D["counts"], {"rank": 6497240, "short": 37257})
        self.assertEqual(sum(m for i, m in D["hist"]), 37257)
        self.assertEqual(D["survivors"], [])

    def test_rotation(self):
        D = read("issued_rotation", 62)
        old = D["old"]
        self.assertEqual(sum(m for i, m in old["counts"]), 812)
        self.assertEqual(len(old["survivors"]), 13)
        self.assertEqual([r[:2] for r in old["blocked"]], old["survivors"])
        adj, _, _, _, E, _, _, _, z = sphere()
        t = D["tests"]
        P = t["cycle"]
        self.assertEqual(t["profile"], [[[14, 11], 28], [[14, 12], 7], [[16, 13], 70]])
        self.assertEqual(list(map(len, t["fails"])), [22] * 7 + [14] * 7)
        self.assertEqual(t["local"], [7] * 15)
        Y = [signature(w, E) for w in t["walks"]]
        self.assertEqual(hints.xors(Y), 0)
        for k, w in enumerate(t["walks"]):
            self.assertEqual([P[i] for i in w], t["walks"][k // 7 * 7 + (k + 1) % 7])
            for i, j in t["fails"][k]:
                T = [v & (z[i] | z[j]) for v in Y if v != Y[k]]
                self.assertEqual(len(T), 13)
                self.assertEqual(len(hints.basis(T)), 13)
                self.assertTrue(Y[k] & z[i] and Y[k] & z[j])
                self.assertEqual(len(hints.basis(T + [Y[k] & z[i]])), 13)
            i, j, a, b, c, d = t["examples"][k]
            self.assertNotIn(i, adj[j])
            self.assertEqual(a ^ b, Y[k] & z[i])
            self.assertEqual(c ^ d, Y[k] & z[j])
            T = [v & (z[i] | z[j]) for v in Y if v != Y[k]]
            self.assertTrue(hints.complete(T + [a, b, c, d], 16))

    def test_stay(self):
        d = read("issued_stay", 62)
        self.assertEqual(d["stats"], [[[False, "paths"], 360], [[True, "paths"], 840]])
        self.assertFalse(d["examples"])
        adj = sphere()[0]
        H = set(range(1, 15))
        # Deleting adjacent vertices rules out a twelve-cycle.
        for i, j in combinations(sorted(H), 2):
            if i not in adj[j]:
                continue
            U = H - {i, j}

            def possible(w, unseen):
                if not unseen:
                    return w[0] in adj[w[-1]]
                return any(possible(w + [v], unseen - {v}) for v in unseen & adj[w[-1]])

            self.assertFalse(possible([min(U)], U - {min(U)}))

    def test_six_moves(self):
        D = read("issued_seat", 62)
        self.assertEqual([x for x, V in D["relaxed"]], [17, 16, 16, 16, 16, 14, 0])
        self.assertEqual([x for x, V in D["protected"]], [17, 16, 16, 16, 16, 16, 0])
        self.assertEqual(D["old"]["groups"], D["new"]["groups"])
        self.assertEqual(
            D["old"]["events"], [[0, 0, 4, 2]] + [[4 * t, 8, 2, 4] for t in range(1, 6)]
        )
        self.assertEqual(D["new"]["events"], [[0, 0, 4, 2]])
        self.assertEqual(len(D["new"]["changes"]), 16)

    def test_displacement(self):
        from fractions import Fraction as F

        D = read("issued_shift", 62)
        p, q, d = (F(v, D["unit"]) for v in D["p_q_d"])
        r = F(D["at"], D["unit"])
        self.assertTrue(0 < p < 1 and 0 < q < 2 and 0 < d < 1 + r)
        self.assertEqual(
            D["late_billionths"],
            int(D["unit"] * (r * r - (d - 2 * r) ** 2 / (4 * (1 + r - d)))),
        )
        self.assertGreater(D["early_billionths"], 600000)
        self.assertGreaterEqual(D["forced_over_1e20"], 99)
        self.assertTrue(all(500 * x > y for x, y in D["rate_gaps"]))
