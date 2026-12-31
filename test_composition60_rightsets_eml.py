"""Use the dated offers and extra equations without their construction order."""

import unittest
from collections import Counter, defaultdict
from functools import cache

from composition.fiftyseven.rightsets import read
from composition.fiftyseven.rightsets_eml import close


def hitting(edges):
    @cache
    def cost(F):
        if not F:
            return 0
        small = min(F, key=len)
        return 1 + min(cost(frozenset(e for e in F if x not in e)) for x in small)

    return cost(frozenset(map(frozenset, edges)))


class Retention(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.Q = read("rightsets_eml", 60)

    def test_patterns(self):
        D = self.Q
        self.assertEqual(D["stall"][:3], ["failed", 10, 42])
        self.assertEqual(D["old"][:3], ["failed", 86, 24])
        self.assertEqual((D["control"]["peak"], D["control"]["entries"]), (19, 1224))
        self.assertEqual(
            Counter(q["goal"] for q in D["options"]),
            {14027: 3, 14029: 1, 14031: 1, 14033: 7},
        )
        for q in D["options"]:
            self.assertTrue(
                {("bjk", ""), ("aeil", "bj")} <= set(map(tuple, q["links"]))
            )
            c = q["preferred"]
            self.assertEqual(hitting(c["conflicts"]), len(c["misses"]) + c["add"])
            self.assertTrue(
                all(set(t) & set(c["misses"] + c["omit"]) for t in c["conflicts"])
            )
            if q["goal"] == 14027:
                T = q["transfer"]["certificate"]
                self.assertEqual(len(T["offers"]), 81)
                m = set(T["blocked"])
                for core in T["cores"]:
                    self.assertFalse(m & set(core))
                    self.assertTrue(set(T["remove"]) & set(core))
                    m.update(core)
                self.assertTrue(set(T["blocked"]) <= set(T["remove"]))

    def test_calendar(self):
        from composition.fiftyfive import fourthlight as lv

        g = lv.extend()
        nodes = sorted(g.nodes)
        self.assertEqual([len(g.nodes), len(g.edges)], [4129, 17679])
        names = {x: lv.name(g, x) for x in nodes}
        requested = sorted({x for t in g.dates for x in t})

        def quotient(C, P):
            classes = defaultdict(list)
            for x in requested:
                classes[C[names[x]]].append(x)
            for i, j in P:
                classes[j].append(nodes[i])
            root, _ = close(g.next, list(classes.values()))
            pinned = {root(T[0]): j for j, T in classes.items()}
            if len(pinned) != len(classes):
                return
            return root, pinned

        def replay(q, R, extra):
            C = q["codes"]
            root, pin = quotient(C, extra + R["trial"]["pins"])
            bill = R["full"]
            self.assertNotIn(bill["sink"], pin.values())
            use = {x: pin.get(root(x), bill["sink"]) for x in nodes}
            U = {}
            for x, k, y in g.edges:
                self.assertEqual(U.setdefault((use[x], k), use[y]), use[y])
            self.assertEqual(len(U), bill["entries"])
            self.assertEqual(len(set(use.values())), bill["size"])
            self.assertTrue(all(use[x] == C[names[x]] for x in requested))
            price = 0
            for H in g.H[1:]:
                for t, W, x in H:
                    c = 0
                    for k in W:
                        d = U[c, k]
                        price += (c ^ d).bit_count()
                        c = d
                    self.assertEqual(c, use[x])
            self.assertEqual(q["goal"], price)
            self.assertEqual(bill["peak"], 12 + max(7, max(use.values()).bit_length()))

        for q in self.Q["options"]:
            replay(q, q, [])
            C = q["codes"]
            H = q["preferred"]
            for conflict in H["conflicts"]:
                self.assertIsNone(quotient(C, [H["requests"][i][:2] for i in conflict]))
            self.assertIsNotNone(
                quotient(
                    C,
                    [
                        t[:2]
                        for i, t in enumerate(H["requests"])
                        if i not in H["misses"] + H["omit"]
                    ],
                )
            )
            if "transfer" in q:
                R = q["transfer"]
                T = R["certificate"]
                for core in T["cores"] + [[v] for v in T["blocked"]]:
                    self.assertIsNone(quotient(C, [T["offers"][i] for i in core]))
                replay(
                    q, R, [s for i, s in enumerate(T["offers"]) if i not in T["remove"]]
                )
