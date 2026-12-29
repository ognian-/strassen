from itertools import combinations, permutations, product
from math import gcd
from unittest import TestCase

from composition.fiftyseven import lastsplit as ls
from composition.fiftyseven import twodates as d
from composition.fiftyseven.slopepairs import det
from composition.fortyseven.common import past


def triples():
    perms = list(permutations(range(2, 6)))
    for M in combinations(combinations(range(6), 3), 3):
        if len(set().union(*M)) != 6:
            continue
        if M == min(
            tuple(sorted(tuple(sorted((0, 1, *P)[v] for v in A)) for A in M))
            for P in perms
        ):
            yield M


def profiles(A):
    V = set()
    for k in range(1, 4):
        for rows in combinations(A, k):
            for cols in combinations(range(2, 6), k - 1):
                a, b = [det([[r[j] for j in (v, *cols)] for r in rows]) for v in (0, 1)]
                if a * b:
                    g = gcd(a, b) * (1 if a > 0 else -1)
                    V.add((a // g, b // g))
    return V


class Dates(TestCase):
    def test_all_three_gate_colours(self):
        # Six points on three triples with nine incidences. Use all
        # edge sign patterns up to multiplying a whole equation by -1.
        rules = [{(1, 1), (1, -1)}]
        rules.extend({(1, s), (a, s * b)} for s in (-1, 1) for a, b in ((1, 2), (2, 1)))
        seen = set()
        for M in triples():
            for S in product(((1, 1), (-1, 1), (1, -1), (-1, -1)), repeat=3):
                A = [[0] * 6 for _ in range(3)]
                for r, T, s in zip(A, M, S, strict=True):
                    for i, t in zip(T, (1, *s), strict=True):
                        r[i] = t
                R = profiles(A)
                self.assertTrue(any(R <= p for p in rules))
                seen.add(frozenset(R))
        self.assertTrue(all(frozenset(p) in seen for p in rules))

    def test_uniform(self):
        X = past(57, "lastsplit")
        self.assertEqual(
            [len(x["joint"]["axes"]) for x in X], [2, 4, 8, 14, 29, 60, 130, 293, 666]
        )
        self.assertEqual([x["new"] for x in X[:7]], [[]] * 6 + [[[683, 1], [743, 1]]])
        self.assertEqual(X[0]["joint"]["axes"], [[2, 2], [3, 1]])
        self.assertEqual(X[1]["joint"]["axes"], [[2, 3], [3, 1], [5, 1], [7, 1]])
        self.assertEqual([X[7]["new"][0], X[8]["new"][0]], [[37, 2], [61, 2]])
        A = past(57, "slopepairs")[:6]
        P = ls.ordered([(1, 1), *((a, b) for r in A for a, b, *_ in r["fresh"])])
        for p in (683, 743):
            self.assertEqual(
                {a * s * pow(b, -1, p) % p for a, b in P for s in (1, -1)},
                set(range(1, p)),
            )
        F = ls.ordered([(1, 1), *(q for r in A for q in r["scaled_first"])])
        self.assertEqual(
            set(range(1, 683))
            - {a * s * pow(b, -1, 683) % 683 for a, b in F for s in (1, -1)},
            {94, 109, 574, 589},
        )
        self.assertFalse(ls.direct(2, 2, 1, [(1, 1)]))

    def test_positive(self):
        C = past(57, "twodates")
        self.assertEqual(
            C["maximal"],
            [
                [12, 36, 50, 50, 50],
                [24, 64, 100, 110, 110],
                [84, 144, 300, 450, 450],
                [120, 256, 590, 770, 770],
            ],
        )
        for n, size, rank, populations, hist, traces in C["forbidden"]:
            self.assertEqual((size, rank), (24, 23 if n == 35 else 22))
            t = [n // gcd(n, x) for x in range(n)]
            for P in populations:
                self.assertEqual(
                    d.marginal([[list(w) for w in d.joint(t, 1, y)] for y in P]), hist
                )
            self.assertNotEqual(sorted(traces[0]), sorted(traces[1]))
        self.assertEqual(C["dates"]["ranks"], [345] + [350] * 15)
        self.assertEqual(C["dates"]["positive"][:2], [3, [[9, 51], [21, 39]]])
        D = {r["size"]: r for r in past(57, "pintrees")}
        self.assertEqual(D[3]["pins"][0][-1], [3, 5, 9, 9, 9, 4])
        self.assertEqual(D[60]["pins"][0][-1], [60, 300, 2448, 3312, 3600, 4])
        self.assertEqual(D[36]["ranks"], [130, 148, 150, 150, 170])
        self.assertTrue(all(not any(r["bad"]) for r in D.values()))
