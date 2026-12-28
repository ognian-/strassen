import json
from collections import deque
from functools import lru_cache
from itertools import combinations
from math import gcd
from pathlib import Path
from unittest import TestCase

from sympy import Matrix

from composition.fiftysix import itinerary as it


def physical(m, cap):
    # No canonical motions. All line permutations, charged edges and row sets.
    _, f, _, rows, _, code = it.setup(m)
    names = {abs(code[k]): v for k, v in rows.items() if code[k]}

    @lru_cache(None)
    def full(u):
        return len(u) >= len(f) and Matrix([names[k] for k in u]).rank() == len(f)

    @lru_cache(None)
    def transitions(p):
        for_return = []
        for i in range(len(p) - 1):
            v = list(p)
            v[i : i + 2] = v[i : i + 2][::-1]
            v = tuple(v)
            cost = sum(x > y for x, y in combinations(v, 2))
            if cost <= cap:
                j = abs(code[sum(1 << x for x in (v + v)[i + 1 : i + 1 + m])])
                for_return.append((v, j))
        return for_return

    home = tuple(range(2 * m))
    start = (home, frozenset())
    q = deque([(start, 0)])
    seen = {start}
    least = None
    while q:
        (p, u), t = q.popleft()
        if full(u):
            if least is None:
                least = t
            if p == home:
                return least, t
        for v, j in transitions(p):
            x = (v, u | {j} if j else u)
            if x not in seen:
                seen.add(x)
                q.append((x, t + 1))
    raise AssertionError("no attainable basis")


class Journey(TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(Path("artifacts/campaign56/itinerary.json").read_text())[
            "frontier"
        ]
        cls.cases = {(m["m"], x["cap"]): x for m in data for x in m["runs"]}

    def test_inventory(self):
        for m, a, b in [(3, 1, 1), (5, 1, 5), (6, 2, 3), (7, 1, 10), (8, 2, 9)]:
            self.assertEqual(
                sorted(r for j, r in self.cases if j == m), list(range(a, b + 1))
            )
        self.assertEqual(len(self.cases), 26)

    def test_full_line(self):
        for m, cap in [(3, 1), (5, 4), (5, 5), (6, 3)]:
            row = self.cases[m, cap]
            self.assertEqual(
                physical(m, cap),
                tuple(len(row[k]["moves"]) for k in ("open", "closed")),
            )

    def test_sleep(self):
        u = [0, 12, 8]

        def dist(seq):
            p = list(range(14))
            levels = []
            for j in seq:
                p[j], p[j + 1] = p[j + 1], p[j]
                levels.append(sum(a > b for a, b in combinations(p, 2)))
            return p, levels

        a, b = dist(u + [9, 9, 1]), dist(u + [1, 9, 9])
        self.assertEqual(a[0], b[0])
        self.assertEqual(a[1][-3:], [4, 3, 4])
        self.assertEqual(b[1][-3:], [4, 5, 4])

    def test_backups(self):
        for cols in [
            ((2, 3), (3, 2), (2, 3)),
            ((0, 2, 3), (2, 0, 3)),
            ((0, 0), (0, 1), (2, 1)),
        ]:
            answer = it.backups(cols)
            d = len(cols)
            menu = list(zip(*cols)) + [
                tuple(int(i == j) for i in range(d)) for j in range(d)
            ]

            def works(plan, d=d):
                return all(gcd(*(a[i] for a in plan)) == 1 for i in range(d))

            self.assertTrue(works(answer))
            self.assertFalse(any(works(z) for z in combinations(menu, len(answer) - 1)))

    def test_physical(self):
        for (m, r), row in self.cases.items():
            for kind in ("open", "closed"):
                obj = row[kind]
                p = list(range(2 * m))
                for x, c in zip(obj["moves"], obj["distance"], strict=True):
                    self.assertIn(x, range(2 * m - 1))
                    p[x], p[x + 1] = p[x + 1], p[x]
                    self.assertEqual(c, sum(a > b for a, b in combinations(p, 2)))
                    self.assertLessEqual(c, r)
                if kind == "closed":
                    self.assertEqual(p, sorted(p))
                self.assertEqual(len(obj["record"]), row["rank"])
