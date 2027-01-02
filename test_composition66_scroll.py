"""Independent checks for the degree-33 and five-circle studies."""

import json
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).parent / "artifacts/campaign66"


def read(name):
    return json.loads((HERE / f"{name}.json").read_text())


class TestScroll(TestCase):
    def test_nodes(self):
        a = read("scroll")
        for t, n in a["thresholds"].items():
            k = int(t)
            self.assertEqual(n, (k + 31) * (k - 1))
            self.assertEqual(n + 1024 - k * (k + 30), 33**2 - 3 * 33 + 3)
        ray = a["quartic"]["unmarked"]
        self.assertEqual(set(ray), {-1, 1})
        self.assertEqual(
            set(map(tuple, a["quartic"]["records"])), set(product((-1, 1), repeat=3))
        )
        self.assertEqual(a["square"], {"plane": [0, -64], "scroll": [7, 4]})
        for row in zip(*a["cubic"]["evaluation"]):
            self.assertEqual(
                sum(x * y for x, y in zip(row, a["cubic"]["missing"])) % 13, 0
            )

    def test_contacts(self):
        c = read("scroll_contacts")
        terms = 0
        for powers in combinations_with_replacement(range(5), 12):
            if all(powers.count(i) or powers.count((i + 4) % 5) >= 2 for i in range(5)):
                terms += 1
        self.assertEqual(terms - c["quotas"]["target"] + 5 * 9, 75)
        self.assertEqual(
            [(i, j, k, a) for i, j, k, _, a in c["nonunits"]],
            [(0, 1, 7, 8), (1, 0, 4, 8)],
        )
        self.assertTrue(all(b for b, _ in c["controls"]))
        s = read("scroll_slots")
        self.assertEqual(s["n"], 1194)
        self.assertEqual([x[-1] for x in s["nullity"].values()], [87, 86])

    def test_first(self):
        x = read("product_first")
        left = 0
        for r in product(range(3), repeat=6):
            if sum(r) % 3:
                continue
            u, v, _, _, p = x["".join(map(str, sorted(r)))]
            self.assertEqual(u, comb(5 + (21 - sum(r)) // 3, 5))
            self.assertEqual(v, sum(p))
            left += u - v
        self.assertEqual(left, 57)

    def test_second_without_determinants(self):
        x = read("product")
        z = (6, 0, 1, 8, 9, 10)
        value = 0
        for v in permutations((0, 1, 5, 7, 8, 10)):
            eps = (-1) ** sum(a > b for a, b in combinations(v, 2))
            for i in range(6):
                w = [s - t + 11 * (i == j) for j, (s, t) in enumerate(zip(z, v))]
                if min(w) < 0:
                    continue
                q = [1]
                for n in w:
                    q = [sum(q[max(0, t - n) : t + 1]) for t in range(8)]
                value += eps * q[7] * (32 - 3 * v[i])
        self.assertEqual(value, 6)
        self.assertEqual(x["rows"][0], [list(z), [0] * 6, [6, 15, 3, 18, 6, 0]])
        self.assertEqual(x["cubic"][1][1], [0, 0, 6, 0, 6, 0, 12])

    def test_grid(self):
        def f(w):
            r = [w.count(i) for i in range(6)]
            return tuple((a - r[-1]) % 3 for a in r)

        weights = [(0, 0)] + list(combinations(range(6), 2))
        pairs = list(combinations_with_replacement(weights, 2))
        for i in range(6):
            decompositions = [(a, b) for a, b in pairs if f(a + b) == f((i,))]
            self.assertEqual(decompositions, [((0, 0), (0, i))])
        for i, j in combinations(range(1, 6), 2):
            self.assertEqual(sum(f(a + b) == f((0, 0, i, j)) for a, b in pairs), 2)

    def test_turn(self):
        c = read("tori")
        self.assertEqual(
            {k: v["local"] for k, v in c["local"].items()}, {"3": 13538, "-3": 13322}
        )
        for v in c["local"].values():
            self.assertEqual([v["all_threes"], v["max_width"]], [2, 1])
        for a, b, pairs in c["probes"]:
            self.assertIn([-3 * a, 0], pairs)
            self.assertIn([0, -b], pairs)
        for h, signed, total, n in c["stock"]:

            def ok(i, t, h=h, signed=signed):
                s = sum(
                    (1 if j % 2 == 0 else h) * (-1 if (j < i) != (j < t) else 1)
                    for j in range(8)
                )
                return (s if signed else abs(s)) >= 3 * (h + 1)

            pre = [[t for t in range(8 + signed) if ok(i, t)] for i in range(8)]
            first = set()
            for z, x in product(range(8), repeat=2):
                y = (3 * x + (0, 3, 4, 1)[z % 4]) % 8
                first.update(product(pre[x], pre[y], pre[z], pre[(3 * z) % 8]))
            last = set(pre[1] + pre[4] + pre[7])
            self.assertEqual(len(first) * len(last), total)
            self.assertEqual((8 + signed) ** 5, n)
