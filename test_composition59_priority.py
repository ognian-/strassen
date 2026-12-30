"""Independent orders, assigned histories, full Hall obstructions and costs."""

import unittest
from collections import Counter
from itertools import combinations, permutations

from composition.fortyseven.common import past


def pairs(terms):
    """Enumerate all disjoint first pairs, then recurse once more."""
    edges = {}
    for i, j in combinations(terms, 2):
        a, b = terms[i], terms[j]
        if sum(x != y for x, y in zip(a, b, strict=True)) == 1:
            edges[i | j] = tuple(
                x if x == y else x ^ y for x, y in zip(a, b, strict=True)
            )
    for k in range(1, len(terms) // 2 + 1):
        for select in combinations(sorted(edges), k):
            if any(i & j for i, j in combinations(select, 2)):
                continue
            yield (
                select,
                {
                    **{i: t for i, t in terms.items() if not i & sum(select)},
                    **{i: edges[i] for i in select},
                },
            )


def all_masks(terms, acts, live, h, budget, stop):
    stock = {1 << i: tuple(t) for i, t in enumerate(terms)}
    ways = {}
    for first, R in pairs(stock):
        if len(first) > budget:
            continue
        next_round = [
            (z, T)
            for z, T in pairs(R)
            if h == 2 and len(R) + len(z) <= len(stock) + budget
        ]
        for then, H in [((), R), *next_round] if stop or not next_round else next_round:
            if then and (h == 1 or len(R) + len(then) > len(stock) + budget):
                continue
            mask = sum(
                1 << j for j, x in enumerate(acts) if x in (H if live else first + then)
            )
            seq = (first, then) if then else (first,)
            ways[seq] = mask
    top = {
        x
        for x in ways.values()
        if not any(x != y and x | y == y for y in ways.values())
    }
    return {k: x for k, x in ways.items() if x in top}


def answer(p, top):
    return max(set(top.values()), key=lambda x: tuple(x >> i & 1 for i in p))


def tag(tree, p):
    word = []
    while tree:
        (i, j), l, r = tree
        word.append(p.index(i) < p.index(j))
        tree = l if word[-1] else r
    return tuple(word)


class Priority(unittest.TestCase):
    def test_pentagon(self):
        D = past(59, "marked")
        p = D["pentagon"]
        self.assertEqual(p["changes"], [1, 2, 1, 0, 0])
        self.assertEqual(
            (sum(r[2] for r in p["two"]), sum(r[3] for r in p["two"])), (5, 3)
        )
        self.assertEqual(
            D["sets"], [[0, 37, 0], [1, 540, 503], [2, 1043, 1006], [3, 1545, 1508]]
        )
        for n, route, steps in p["paths"]:
            orders = list(permutations("XaeY")) if n == 24 else ["XaeY", "XeaY"]
            for d, options in enumerate(steps, 1):
                for loss, choice in enumerate(options):
                    required = {
                        3 * t + j
                        for t in route[:d]
                        for j, m in enumerate(D["trees"][t])
                        if (
                            "a" in m
                            and "e" in m
                            and "Y" not in m
                            and (n == 2 or len(m) == 2)
                        )
                    }
                    if len(required) <= loss:
                        self.assertIsNone(choice)
                    else:
                        self.assertEqual(len(choice), loss + 1)
                        self.assertTrue(required.issuperset(choice))
                        for u, v in combinations(orders, 2):
                            if (u.index("a") < u.index("e")) == (
                                v.index("a") < v.index("e")
                            ):
                                continue
                            for q in choice:
                                m = D["trees"][q // 3][q % 3]
                                self.assertNotEqual(
                                    max(m, key=u.index), max(m, key=v.index)
                                )

    def test_actual_runs(self):
        result = past(59, "decisions")
        self.assertEqual(len(result["rows"]), 28)
        for (j, acts, r), (_, case) in zip(
            result["rows"], past(49, "obstructions"), strict=True
        ):
            self.verify(j, acts, r, case, False)
            self.verify(j, acts, r["stop"], case, True)

    def verify(self, j, acts, r, case, stop):
        groups = []
        raw = []
        for k, (live, h, b, s, plan) in enumerate(r["panels"]):
            F = all_masks(case[-1], acts, live, h, b, stop)
            raw.append(F)
            G = {i: {p[0] for p, t in F.items() if t == i} for i in set(F.values())}
            groups.append(G)
            seen = {}
            for p in permutations(range(len(acts))):
                t = answer(p, F)
                mark = tag(s["tree"], p)
                self.assertEqual(t, seen.setdefault(mark, t))
            self.assertEqual(max(map(len, seen)), s["adapt"])
            self.assertEqual(len(set(seen.values())), s["outputs"])
            self.assertEqual(len(s["witnesses"]), s["comparisons"])
            for (x, y), p in s["witnesses"]:
                a = p.index(x)
                self.assertEqual(p[a + 1], y)
                self.assertNotEqual(
                    answer(p, F), answer(p[:a] + [y, x] + p[a + 2 :], F)
                )
            banks = [tuple(u) for u in plan["first"]]
            self.assertTrue(all(any(x in S for x in banks) for S in G.values()))
            self.assertFalse(
                any(
                    all(not set(T).isdisjoint(S) for S in G.values())
                    for T in combinations(set.union(*G.values()), len(banks) - 1)
                )
            )
        E = r["early"]
        fixed = Counter()
        for G, F, scheme in zip(groups, raw, E["plans"], strict=True):
            for i, v in Counter(
                next(iter(S)) for S in G.values() if len(S) == 1
            ).items():
                fixed[i] = max(fixed[i], v)
            self.assertEqual(set(G), {x for x, a, p in scheme})
            self.assertEqual(len(G), len({a for x, a, p in scheme}))
            for x, a, p in scheme:
                self.assertEqual(E["slots"][a], p[0])
                self.assertEqual(F[tuple(map(tuple, p))], x)
        self.assertEqual(fixed, Counter(map(tuple, E["slots"])))
        self.assertEqual(len(fixed), len(E["first"]))
        self.assertEqual(
            sum(fixed.values()), 8 if j in [24, 27] else 4 if j == 28 else 2 + stop
        )
        bad = set()
        perms = list(permutations(range(len(acts))))
        for (u, v), (idx, (i, t)) in r["obstructions"]:
            self.assertTrue(groups[u][i].isdisjoint(groups[v][t]))
            self.assertEqual(
                (i, t), (answer(perms[idx], raw[u]), answer(perms[idx], raw[v]))
            )
            bad.add((u, v))
        length = len(r["contracts"])
        self.assertTrue(
            any(set(combinations(c, 2)) <= bad for c in combinations(range(8), length))
        )
        self.assertEqual(
            sorted(x for c, p in r["contracts"] for x in c), list(range(8))
        )
        for c, plan in r["contracts"]:
            self.assertEqual(
                {tuple(t) for t, paths in plan["contingent"]},
                {tuple(answer(p, raw[q]) for q in c) for p in perms},
            )
            for t, paths in plan["contingent"]:
                self.assertEqual(len({tuple(z[0]) for z in paths}), 1)
                self.assertEqual(
                    t,
                    [
                        raw[q][tuple(map(tuple, z))]
                        for q, z in zip(c, paths, strict=True)
                    ],
                )

        joint = next(reversed(r["combined"].values()))[0]
        seen = {}
        for p in perms:
            T = tuple(answer(p, F) for F in raw)
            w = tag(joint["tree"], p)
            self.assertEqual(seen.setdefault(w, T), T)
        self.assertEqual(joint["outputs"], len(set(seen.values())))
        self.assertEqual(joint["adapt"], max(map(len, seen)))
