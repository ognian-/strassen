"""Independent controls on restored Campaign XXII histories."""

import json
import unittest
from collections import Counter, namedtuple
from fractions import Fraction
from itertools import combinations, permutations, product

from composition.campaign22 import ARCHIVE
from composition.geometry import basis, evaluate, indices
from composition.lift import coefficients, lift
from composition.panels import bits
from composition.twentytwo import (
    boxes,
    chiral,
    eml,
    jets,
    marks,
    packing,
    pascal,
    stock,
    targets,
)


def saved(panel):
    return json.loads((ARCHIVE/(panel + ".json")).read_text())


class Histories(unittest.TestCase):
    def test_capacity_fold(self):
        port = namedtuple("Port", "column label")
        node = namedtuple("Node", "required_terms produced_terms")
        a, b, x, y = port(0, "a"), port(1, "b"), port(1, "x"), port(2, "y")
        # x and b collide in one order. Both orders have the same prerequisites.
        supply = Counter([a, b])
        left, right = node([a], [x]), node([b], [y])
        bad, good = (stock.envelope(order) for order in permutations((left, right)))
        self.assertEqual(bad[:2], good[:2])
        self.assertEqual(stock.active(bad, supply), (True, False, 2))
        self.assertEqual(stock.active(good, supply), (True, True, 2))
        for order in permutations((left, right, node([x, y], [a]))):
            t = stock.envelope(order)
            self.assertEqual(t, stock.compose(stock.envelope(order[:1]), stock.envelope(order[1:])))
            for n in range(4):
                for sub in combinations([a, b, x, y], n):
                    available = Counter(sub)
                    self.assertEqual(t[1]-available, stock.missing(order, sub))

    def test_actual_orders(self):
        a = saved("stock")
        records = a["trials"]
        self.assertEqual(sum(len(x["profiles"]) for x in records), 378)
        self.assertEqual(sum(x["extra"].get("orders", 0) for x in records), 432)
        self.assertEqual(sum(len(r["minima"]) > 1 for r in records), 1)
        for t in records:
            deficits = [Counter(dict(q[1])) for q in t["profiles"]]
            self.assertTrue(all(deficits))
            self.assertTrue(all(any(Counter(dict(m)) <= q for m in t["minima"]) for q in deficits))
            self.assertFalse(t["extra"].get("ready", 0))

    def test_mark_tree(self):
        a = saved("marks")
        self.assertEqual(len(a["cases"]), 91)
        self.assertEqual(sum(r["count"] for r in a["cases"]), 2899)
        self.assertEqual(sum(n for d, n in a["counts"] if d[4] > d[2]), 9)
        r = next(r for r in a["cases"] if r["shape"] == [2,3,4] and r["t"] == 1118792)
        p = r["panels"][0]
        self.assertEqual(p["rows"], [[0, 68, [8, 0, 1, 3, 3, 0]]])
        for i, recipe in enumerate(r["recipes"]):
            s = tuple(r["shape"])
            self.assertEqual(evaluate(s, recipe), r["t"])
            self.assertEqual(bool(lift(s, recipe, bits(s, r["t"]))), bool(r["valid"][i]))
            # First minimax tree must identify the original recipe.
            tree = p["example"][2][0]
            while tree[0] != -1:
                tree = tree[1+int(bool(p["masks"][i] & (1 << tree[0])))]
            self.assertEqual(tree[1], i)

    def test_common_does_not_reduce_to_pairs(self):
        opts = [3, 6, 5]
        for i, j in combinations(range(3), 2):
            self.assertTrue(opts[i] & opts[j])
        self.assertEqual(marks.minimax([0,1,2], opts, [1,2])[0], 1)

    def test_pascal_jets(self):
        panel = saved("pascal")
        self.assertEqual(len(panel["jets"]), 52)
        for mu, n, order, _, ranks in panel["jets"]:
            self.assertEqual(order, sum(mu)-max(mu))
            self.assertTrue(ranks[-1] == n and all(r < n for r in ranks[:-1]))
        self.assertEqual(len(pascal.triangle()["nonzero"]), 6)
        self.assertEqual(pascal.check_content((2,2,2))[2], 4)
        self.assertEqual(pascal.signed_grafts(5)[3][:2], [132, 0])

    def test_prices(self):
        for r in saved("chiral")["rows"][:3]:
            m = r["m"]
            bound = r["strict"]["span"]
            def valid(w):
                values = [(y-x)*2**j*3**(m-2-j) for x, y in combinations(w, 2)
                          for j in range(m-1)]
                return len(values) == len(set(values))
            self.assertTrue(valid(r["strict"]["weights"]))
            self.assertFalse(any(valid([0, *tail]) for tail in combinations(range(1, bound), m-1)))

    def test_fresh_queries(self):
        data = saved("chiral")["rows"][-1]
        self.assertEqual(data["reset"]["answers"], 1344)
        self.assertEqual(data["same"]["answers"], 1036)
        for q in data["adaptive"]:
            answers = {}
            for mask, path in q["paths"]:
                last = ()
                for s in path:
                    self.assertEqual(answers.setdefault(last, s), s)
                    last += ((mask & s).bit_count(),)
                self.assertNotIn(last, answers)
                answers[last] = -1
        self.assertEqual(data["strict"]["adaptive"], 4)
        self.assertEqual(max(r["depth"] for r in data["adaptive"]), 3)

    def test_delayed_identification(self):
        data = saved("chiral")["rows"]
        self.assertEqual([x["joint"]["span"] for x in data], [4,8,14,24,37])
        for r in data:
            m = r["m"]
            w = r["joint"]["weights"]
            mask = r["joint"]["fixed"][1]
            replay = chiral.probe(w, [1 << i for i in indices(mask)], False)
            self.assertEqual(replay["states"], replay["answers"])
            self.assertEqual(r["joint"]["adaptive"][0], m-3)

    def test_dynamic_index(self):
        a = ((0,1), (2,), (3,))
        b = ((0,), (2,3), (3,))
        full, maximum = boxes.Cache(True), boxes.Cache(False)
        for delta, requests in [(1,[a]), (0, sorted([a,b])), (-2,[b]), (0, sorted([a,b]))]:
            t = [0]*729
            t[21] = delta
            t[30] = -delta
            expected = boxes.b.direct(t, requests)
            self.assertEqual(full.query(requests, t)[1], expected)
            index = max(range(len(requests)), key=lambda i: max(map(abs, expected[i])))
            win, score, atom = maximum.query(requests, t)[1]
            self.assertEqual(win, requests[index])
            self.assertEqual(sum(x*y for x,y in zip(coefficients(boxes.SHAPE, [atom]),t)), score)

    def test_rewiring(self):
        rows = saved("targets")["records"]
        self.assertEqual(sum(bool(r["first_nonaffine"]) for r in rows), 64)
        self.assertTrue(all(len(basis(r["columns"])) == 13 for r in rows))
        row = rows[0]
        x, y, p = row["x"], row["y"], row["perm"]
        a, b = [targets.normalize(16, targets.relabel(p, v)) for v in (x,y)]
        for word in range(8192):
            t = targets.linear_wire(x ^ y, word)
            permuted = targets.normalize(16, targets.relabel(p, t))
            self.assertEqual(targets.linear_wire(a ^ b, targets.recode(row["columns"], word)), permuted)

    def test_stateful_execution(self):
        for make in [lambda: eml.polynomial(5, [3, 7]), lambda: eml.walsh(3)]:
            methods, expected = make()
            for m in methods:
                self.assertEqual(m["work"](), expected)
        r = next(p["rows"] for p in saved("eml") if p["name"] == "walsh4")
        self.assertGreater(r[2]["source"]["ops"], r[1]["source"]["ops"])
        self.assertLess(r[2]["eml"]["ops"], r[1]["eml"]["ops"])

    def test_intertwiners(self):
        marked = saved("jets")["marked"]
        self.assertEqual(marked[-2]["levels"], [4,5,6,7])
        self.assertEqual(marked[-1]["levels"], [5,6,6,8,9])
        for case in marked:
            d, q = case["d"], case["levels"][-1]
            for x in range(-d, d+1):
                a, b = [sum(v*x**i for i,v in enumerate(case[k])) for k in ("a","b")]
                self.assertEqual(a*x**d+b*(x-3)**d, 3**q)
            self.assertEqual(jets.smith(d, d, 0), case["profiles"][-1][0])

    def test_witt(self):
        for x,y in product(range(0, 729, 37), repeat=2):
            u, v = jets.balanced(x,6), jets.balanced(y,6)
            for mul in (True, False):
                z = jets.ghost_result(u,v,mul)
                self.assertEqual(z, (x*y if mul else x+y) % 729)
                for d in (2,3,4,5):
                    self.assertEqual(z % 3**d, jets.ghost_result(u[:d],v[:d],mul))

    def test_flags(self):
        # Coordinate scores square *after* accumulation, so cross-level terms matter.
        for a,b in product(product(range(3), repeat=2), repeat=2):
            def flag(x):
                return packing.flag([[1 << i for i,v in enumerate(x) if v <= j] for j in range(2)])
            d, _ = packing.pair(flag(a), flag(b), 2)
            self.assertEqual(d, sum((x-y)**2 for x,y in zip(a,b)))
        self.assertEqual(packing.controls()["copied"], ["5/4", "25/16", "17/8"])

    def test_one_pair(self):
        data = saved("packing")
        for r in data["overlaps"] + [p[k] for p in data["parity"] for k in ("common","separate")]:
            for role, col in (("before",3),("after",4)):
                rows = r["branches"]
                val = [sum(q[1]*q[col][i] for q in rows) for i in range(len(r["pairs"]))]
                self.assertEqual([min(val), [i for i,z in enumerate(val) if z == min(val)]], r[role][2:])
                self.assertEqual(r[role][0], sum(q[1]*min(q[col]) for q in rows))
            first, independent, shared = map(Fraction, r["moments"])
            self.assertEqual(first*first, independent)
            self.assertGreaterEqual(shared, independent)
        p = next(p for p in data["parity"] if p["centre"] == 3085553)
        self.assertEqual(p["common"]["common"], [2,4])
        self.assertEqual(p["separate"]["common"], [4,16])
        self.assertEqual(p["common"]["after"][:3], [16997,17281,17347])
