"""Independent enumeration of choices and polynomial differences for joint patches."""

from collections import Counter
from itertools import combinations, product
from math import prod
from random import Random
from types import SimpleNamespace
from unittest import TestCase

from composition.fiftyfour._patchdiagram import Tree
from composition.fiftyfour._patchpaint import evaluator
from composition.fiftyfour._patchprice import optimal
from composition.fiftyfour._rdic import paint
from composition.fiftyfour.common import past


class Diagrams(TestCase):
    def test_group_colours(self):
        r = Random(513154)
        for _ in range(120):
            labels = [(a, b) for a in range(4) for b in range(3)]
            links = {(a, 2, b, 2) for a, b in combinations(range(4), 2)}
            for (a, i), (b, j) in combinations(labels, 2):
                if a < b and r.randrange(5) == 0:
                    links.add((a, i, b, j))
            bad = tuple(sorted(links))
            G = [tuple((1 << i) if a == b else 0 for b in range(4)) for a, i in labels]
            for _ in range(4):
                x, y = r.sample(G, 2)
                z = tuple(u | v for u, v in zip(x, y))
                if not any(z[a] >> i & 1 and z[b] >> j & 1 for a, i, b, j in bad):
                    G.append(z)
            G = tuple(sorted(set(G)))
            self.assertEqual(evaluator(bad)(G), paint(bad, G)[3:])

    def test_exact_cardinality(self):
        R = Random(5427)
        for _ in range(15):
            D = Tree()
            choices = []
            costs = []
            contracts = []
            coeff = Counter()
            prices = []
            rows = []
            for j in range(5):
                g = []
                for _ in range(1 + R.randrange(3)):
                    ids = []
                    for _ in range(1 + R.randrange(2)):
                        ids.append(len(rows))
                        b = R.randrange(3)
                        rows.append((None, None, None, (b,)))
                        prices.append(b)
                    g.append(ids)
                D.axis(g, SimpleNamespace(trials=rows))
                choices.append([None, *[t for G in g for t in G]])
            classes = {}
            # Reconstruct the direct-to-packet map from contiguous ids.
            for first, n in D.count.items():
                for x in range(first, first + n):
                    classes[x] = first
            rules = set()
            for h in range(25):
                A = sorted(R.sample(range(5), 1 + R.randrange(4)))
                s = tuple(R.choice(D.options[j]) for j in A)
                g = D.clause(s)
                if h % 5 == 1 and len(s) > 1:
                    rules.add(s)
                    contracts.append(g)
                else:
                    v = R.randrange(-2, 3)
                    coeff[s] += v
                    costs.append(D.apply(lambda u, v=v: u * v, g))
            self.assertEqual(
                D.coefficients(costs), {k: t for k, t in coeff.items() if t}
            )
            out, _ = optimal(D, contracts, costs)
            best = [Counter() for g in range(6)]
            for A in product(*choices):
                ids = tuple(x for x in A if x is not None)
                y = {classes[i] for i in ids}
                if any(y.issuperset(s) for s in rules):
                    continue
                b = sum(prices[i] for i in ids) + sum(
                    t for s, t in coeff.items() if y.issuperset(s)
                )
                best[len(ids)][b] += 1
            for z, c in zip(out, best, strict=True):
                if c:
                    self.assertEqual(z[:3], (sum(c.values()), min(c), c[min(c)]))
                else:
                    self.assertIsNone(z)

    def test_restoring_a_pair(self):
        D = Tree()
        for i in range(3):
            D.axis([[i]], SimpleNamespace(trials=[(0, 0, 0, (0,))] * 3))
        # At site two, either of the other edits alone would invalidate
        # a request. Both restore it. Check the two mismatch directions.
        A = D.clause((0, 2))
        B = D.clause((1, 2))
        p, miss, restore = D.contract([D.apply(lambda a, b: a ^ b, A, B)])
        self.assertEqual((p, miss, restore), ({(0, 2), (1, 2)}, [], [(0, 1, 2)]))
        p, miss, restore = D.contract([D.apply(min, A, B)])
        self.assertEqual((p, miss, restore), (set(), [(0, 1, 2)], []))


class Physical(TestCase):
    def test_coefficients(self):
        p = past(54, "thirdpatch")
        q = past(54, "patchclosure")
        t = past(54, "patchglobal")
        labels = Counter()
        triple = Counter()
        for g, h in zip(p["groups"], q["groups"], strict=True):
            self.assertEqual(g["group"], h["group"])
            labels.update(dict(g["counts"]))
            triple.update({i: n for (d, i), n in h["spectrum"] if d == 3})
            self.assertTrue(all(k <= 3 for (k, _), _ in h["spectrum"]))
            self.assertEqual(h["dimensions"][3], 0)
            for x in h["settings"]:
                self.assertFalse(x["hidden"])
                A = x["profile"]
                self.assertEqual(sum(r[0] for r in A if r), x["sum"])
                self.assertEqual(
                    x["best"][:3],
                    list(min((r[1], j, r[2]) for j, r in enumerate(A) if r)),
                )
        self.assertEqual(triple, Counter({-2: 12, -1: 40, 1: 688}))
        self.assertEqual(labels["common"], labels["pairs_refused"] + labels["pairwise"])
        self.assertEqual(sum(n for _, n in p["local_spectrum"]), 27558079)
        self.assertEqual(labels["additive_pairs"], 27412145)
        for i, n in enumerate(t["global"], 1):
            self.assertEqual(
                n,
                [
                    prod(w[i][j] for w in t["lines"]) << (234 if j == 2 else 0)
                    for j in range(3)
                ],
            )
        self.assertEqual(t["global"][1][:2], [130459631616, 66795331387392])

    def test_physical_readback(self):
        signs = []
        for ex in past(54, "thirdfull")["examples"]:
            rows = [p for _, p in ex["paths"]]
            self.assertEqual({w for w, _ in rows}, {44931})
            h = [-1, 1, 1, 1, -1, -1, -1, 1]
            mu = sum(x * b[1] for x, b in zip(h, rows, strict=True))
            self.assertEqual(sum(x[-1] for x in ex["nodes"]), mu)
            signs.append(mu)
        self.assertEqual(signs, [1, -1])
        a = past(54, "patchglobal")
        self.assertEqual(a["audit"]["graphs"], [[45013, 42], [45013, 36]])
        self.assertEqual(a["regimes"], [[[3, 2], 1 << 259], [[6, 4], 3 << 259]])
