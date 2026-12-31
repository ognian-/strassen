"""Third-order controls and replay of all 1,470 legal signed suffixes."""

from collections import Counter
from itertools import combinations, permutations
from math import gcd
from unittest import TestCase

from composition.fiftyseven.movement import read
from composition.sixty import movement_advice as adv
from composition.sixty import movement_lines as ln
from composition.sixty import movement_stars as st


class Control(TestCase):
    def test_prior(self):
        old = read("jacobisearch", 59)["levels"][-1]
        new = read("movement_stars", 60)[0]
        self.assertEqual(
            (old["aut"], old["count"], old["orbits"]),
            (new["automorphisms"], new["named"], new["stars"]),
        )
        self.assertEqual(sum(r["jobs"] for r in new["by_deficiency"]), 53130)
        for t, n in [(4, 8873), (5, 515007)]:
            self.assertEqual(st.census(t, t, True)["named"], n)

        def named(q):
            a = {
                e: len({q[i] for i in range(4) if i not in e}) == 2
                for e in combinations(range(4), 2)
            }
            return [sorted(v for e, v in a.items() if i in e) for i in range(4)], a[
                0, 1
            ]

        self.assertEqual(named("AABB")[0], named("ABAB")[0])
        self.assertNotEqual(named("AABB")[1], named("ABAB")[1])

    def test_third(self):
        new = read("movement_lines", 60)
        for q in ["path", "triangle"]:
            V = new[q]["supports"]
            failed = []
            for e in combinations(range(9), 3):
                allowed = [v for i, v in enumerate(V) if i not in e]
                if not any(
                    all(v >> j & 1 for v, j in zip(allowed, p, strict=True))
                    for p in permutations(range(6))
                ):
                    failed.append(list(e))
            self.assertEqual(new[q]["forbidden"], failed)
            self.assertEqual(
                sorted(Counter(i for e in failed for i in e).values()),
                [1] * 6 + [2] * 3,
            )
        self.assertEqual(new["sizes"][-1], [17, 4315])
        self.assertTrue(ln.contracts((2, 2, 2), (), (), 0))
        _, u, v, s = new["expanded_collisions"][0]
        self.assertFalse(ln.contracts(*u))
        self.assertTrue(ln.contracts(*v))
        for a in (u, v):
            self.assertEqual(list(ln.profile(*map(tuple, a[:3]), a[-1])), s)

    def test_prefixes(self):
        data = read("movement_advice", 60)
        S, U = adv.setup()
        self.assertEqual(U, data["U"])
        self.assertEqual(Counter(data["bits"]), {-1: 54, 0: 27, 1: 24})
        for i, (r, E) in enumerate(
            zip(data["orders"], read("erased", 57)["ends"], strict=True)
        ):
            self.assertEqual(len(r["paths"]), 105)
            for x, b, p in zip(data["cases"], data["bits"], r["paths"], strict=True):
                self.assertEqual(p[:2], r["ordered"][max(0, b)])
                current = tuple(E["order"])
                height = E["height"]
                R = []
                for j in p:
                    _, current, height, z = next(
                        w for w in S.children(current, height) if w[0] == j
                    )
                    self.assertLessEqual(height, 13)
                    R.append([z.values[k] for k in x])
                if len(x) == 1:
                    self.assertEqual(gcd(*(v[0] for v in R)), 1)
                else:
                    self.assertEqual(
                        gcd(*(a * d - b * c for (a, b), (c, d) in combinations(R, 2))),
                        2,
                    )
                if len(p) == 5:
                    self.assertIn((i, x), [(2, [4, 24]), (11, [4, 24])])
        self.assertEqual([x[0] for x in data["collisions"]], [1, 12])
