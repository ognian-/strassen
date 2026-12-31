from unittest import TestCase

from composition.fortyseven.common import past


class Fifth(TestCase):
    def test_interrogation(self):
        for shape, (S, M), saved in past(59, "ballotfive")["calls"]:
            self.assertEqual(
                S[:4], [210, 14, 9, 406] if shape[0] == 4 else [280, 6, 10, 406]
            )
            self.assertEqual(sum(m for u, x, m in M), 406)
            self.assertTrue(all(0 < u <= x for u, x, _ in M))
            self.assertGreater(saved, 0)

    def test_calendar(self):
        data = past(59, "ballotfive")["calendar"]
        self.assertEqual(data["three"], 1389)
        self.assertEqual(sum(k for n, k in data["supports"]), 42)
        p, q, j, a, b, v = data["fixed"]
        self.assertEqual(j, 2)
        self.assertEqual(p[j], q[j])
        self.assertNotEqual(a, b)
        self.assertEqual([max(a), max(b)], [v, v])

    def test_sixteen(self):
        from itertools import combinations

        from composition.fiftyfour._equal import Library

        rates = {tuple(a): v for a, v in past(56, "firstfour")["prices"]}
        library = Library(past(54, "shelves"))
        rates[1, 1, 1, 0] = -library.price(library.pool, (), (1, 1, 1, 0))[0]
        seen = set()
        reports = set()
        for mask in range(16):
            H = [2, 3, 4, 5]
            P = [6, 7, 8, 9]
            X = [H[i] if mask >> i & 1 else P[i] for i in range(4)]
            Y = [P[i] if mask >> i & 1 else H[i] for i in range(4)]
            w = H + [X[0], 0, X[1], X[2], 1, X[3]] + Y + H + P + [0, 1] * 3
            live = [i for i, x in enumerate(w) if x in w[i + 1 :]]
            reports.add(
                (
                    tuple(live),
                    tuple(i for i, x in enumerate(w) if x in (0, 1)),
                    tuple((w.index(g), w[w.index(g) + 1] == g) for g in H),
                )
            )
            bills = []
            for j in [4, 6, 7, 9]:
                k = 5 if j < 7 else 8
                best = 0
                for a, b in combinations([i for i in live if i not in (j, k)], 2):
                    costs = [[0] * w.count(x) for x in range(10)]
                    for v in (j, k, a, b):
                        costs[w[v]][w[:v].count(w[v])] = 2 if v == j else 1
                    best = max(best, sum(rates[tuple(c)] for c in costs if any(c)))
                bills.append(best)
            self.assertEqual(bills, [2209 if mask >> i & 1 else 2010 for i in range(4)])
            seen.add(tuple(bills))
        self.assertEqual((len(seen), len(reports)), (16, 1))
