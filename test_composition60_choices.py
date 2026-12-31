"""Independent short checks on the calibration experiments of LX."""

import json
import unittest
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

from composition.fiftyeight.choicesoffset import capacity
from composition.fiftyfive.splitcores import OLD
from composition.sixty import choicescalendar as calendar
from composition.sixty import choicescurrent as currents


def panel(name):
    path = Path(__file__).parent / "artifacts" / "campaign60" / f"choices{name}.json"
    return json.loads(path.read_text())


class TestChoices(unittest.TestCase):
    def test_wheel(self):
        D = panel("wheel")
        graph, rim, v, proof = D["splice"]
        self.assertEqual((len(rim), v), (5, 18))
        for keep, (controls, splits) in zip(
            [OLD, *[[e] for e in OLD]], proof, strict=True
        ):
            for i, s in enumerate(controls):
                self.assertEqual(len(s), v + 1)
                self.assertTrue(all(s[x] != s[y] for x, y in keep))
                self.assertEqual(
                    [j for j, (x, y) in enumerate(graph) if s[x] == s[y]], [i]
                )
            for i, row in enumerate(splits):
                edges = [e for e in graph if i in e]
                self.assertEqual(len(row), (1 << len(edges)) - 1)
                for j, s in enumerate(row, 1):
                    if not s:
                        self.assertEqual(j, len(row))
                        continue
                    self.assertTrue(all(s[x] != s[y] for x, y in keep))
                    for e in graph:
                        a, b = (
                            v + 1 if x == i and j >> edges.index(e) & 1 else x
                            for x in e
                        )
                        self.assertNotEqual(s[a], s[b])
        for n, rings, w in D["hub"]:
            self.assertEqual(sum(t for _, t in w["census"]), 1 << len(w["columns"]))
            self.assertEqual(len(w["cycle"]), int(n == 5))
            for ring in rings:
                self.assertTrue(all(z != ring[i - 1] for i, z in enumerate(ring)))
        for t, _, common, row in D["stock"]:
            self.assertEqual(bool(common), t == 42)
            self.assertFalse(row["cycle"])
            self.assertEqual(len(row["minimal"]), int(t == 43))

    def test_fork_witnesses(self):
        D = panel("boxes")
        R = D["rules"]
        self.assertEqual(len(R["codes"]), 1497)
        self.assertEqual(
            min((m.bit_count(), m, a, b) for m, a, b in R["prices"] if a < b),
            (5, 94, 2, 3),
        )
        self.assertEqual(len(R["prices"]), 511)
        C = D["cuts"]
        self.assertEqual(len(C["joint"]), 72)
        for u, v, (steps, path, end) in C["joint"]:
            flags = iter([u, v])
            A = {path[0]}
            self.assertLess(path[0], 2)
            for i, (job, flag) in enumerate(steps):
                a, b, d = C["windows"][job]

                def allowed(x, y, a=a, b=b, d=d):
                    return all(
                        j == k or a <= j <= b and a <= k <= b and abs(j - k) <= d
                        for j, k in zip(C["orders"][x], C["orders"][y], strict=True)
                    )

                mask = next(flags) if flag else 63
                self.assertTrue(
                    allowed(path[i], path[i + 1]) and (mask >> path[i + 1] & 1)
                )
                A = {y for x in A for y in range(2) if mask >> y & 1 and allowed(x, y)}
            self.assertEqual(sum(1 << j for j in A), end)
            self.assertLess(path[-1], 2)
            self.assertNotIn(path[-1], A)
            self.assertIsNone(next(flags, None))

    def test_constant_fourth(self):
        D = panel("exception")
        self.assertEqual(sum(v for _, v in D["sizes"]), 102)
        totals = []
        for j, h, p, q, d, other, L, R, rows, hist in D["tests"]:
            self.assertIn(d, L)
            self.assertIn(d, R)
            self.assertEqual(d & R[1], R[1])
            self.assertEqual(d.bit_count(), 4)
            self.assertTrue(all(v & d in (0, d) for v in (p, q)))
            self.assertTrue(
                all(any(v & t not in (0, t) for v in (p, q)) for t in other)
            )
            expected = [
                x
                for x in range(32768)
                if (x ^ p).bit_count() == 8
                and (x ^ q).bit_count() == 8
                and all(x & t in (0, t) for t in [R[0], R[1], d])
            ]
            self.assertEqual([r[0] for r in rows], expected)
            costs = [
                sum(
                    any(v & t == v and b >> i & 1 for i, t in enumerate([*R[:3], d]))
                    for v in R
                )
                for b in range(16)
            ]

            def fee(m, costs=costs):
                cover = [k for k in range(16) if not m >> k & 1]
                if not cover:
                    return [0, 0]
                return [min(k.bit_count() for k in cover), min(costs[k] for k in cover)]

            for x, a, b, l, r, m, f in rows:
                self.assertEqual(fee(r), f)
                self.assertEqual(fee(r & 255), m)
            pairs = [(m, f) for x, a, b, l, r, m, f in rows if a == b]
            totals.append(
                [
                    j,
                    len(pairs),
                    sum(m != f for m, f in pairs),
                    *(sum(m[u] - f[u] for m, f in pairs) for u in [0, 1]),
                ]
            )
        self.assertEqual(
            totals,
            [
                [258, 20, 8, 2, 32],
                [259, 20, 12, 12, 84],
                [298, 17, 12, -12, -18],
                [299, 14, 13, -15, -39],
            ],
        )

    def test_calendar_price_intervals(self):
        d = panel("calendar")
        for n, row, best, ordered in d["prices"]:
            self.assertEqual(ordered, comb(n, n // 2))
            if n <= 11:
                sets = [set() for _ in range(n + 1)]
                for i in range(1 << n):
                    sets[i.bit_count()].add((i | i >> 1) & ((1 << (n - 1)) - 1))
                self.assertEqual(row, list(map(len, sets)))
                self.assertEqual(row, calendar.spectrum(n))
            self.assertEqual(best, max(row))
        self.assertEqual(max(d["large"]), 227264297810795)
        for shape, controls, z, A in panel("edits"):
            self.assertFalse(z["passed"])
            self.assertEqual(A[-1][:2], [3, 28])
            self.assertEqual(A[-1][3], 0)
            self.assertLess(A[-1][4], 50000000)
            self.assertEqual(
                Counter(a for a, n, t in controls if a == t),
                Counter({17: 3, 18: 4}) if shape[0] == 4 else Counter({17: 3}),
            )

    def test_compiler(self):
        D = panel("compiler")
        self.assertEqual(len(D["scripts"]), 9)
        for span, p, w, q, t, g, blur in D["scripts"]:
            self.assertEqual(w[q : q + 2], [92, 97])
            self.assertEqual(w[t : t + 2], [116, 121])
            self.assertEqual([c - g[0][0] for c, d in g], [0, 1, 1, 1])
            self.assertEqual([z for z, _ in blur], [[1, 0, 0, 0], [1, 1, 1, 1]])
        seen = []
        for cases, _, data, _ in D["questions"]["groups"]:
            seen += cases
            for i, r in enumerate(data):
                valid = dict(r["valid"])
                self.assertEqual(len(valid) + len(r["invalid"]), 255)
                for cost, parts in [r["late"], *(e for a in r["plans"] for e in a)]:
                    self.assertEqual(sum(parts), 255)
                    self.assertTrue(all(x in valid for x in parts))
                    self.assertTrue(all(x & y == 0 for x, y in combinations(parts, 2)))
                self.assertEqual(r["late"][0], sum(valid[x][4] for x in r["late"][1]))
                if cases[0] in (24, 27):
                    self.assertFalse(r["all"])
                    self.assertEqual(
                        (r["plans"][1][2][0], r["late"][0]), (9, 13) if i else (8, 11)
                    )
        self.assertEqual(sorted(seen), list(range(1, 29)))
        self.assertEqual(len(D["stock"][0]), 42)

    def test_rotations(self):
        r = panel("rot")
        self.assertEqual(len(r["graphs"]), 128)
        for (t, k, q, d1, d2, D), K, *_ in r["graphs"]:
            self.assertEqual(D, 2 * q - 1 - d1 - d2)
            if t == 3 and k == 2 and q < 5:
                self.assertEqual(
                    capacity(6, [(0, 1), (1, 2), (0, 2), (3, 4), (3, 5)], q), K
                )
        boards, dates = r["physical"]
        self.assertEqual(dates, [22, *[12 * i + 11 for i in range(2, 12)]])
        for j, keys, items in boards:
            self.assertEqual(Counter(len(K) for _, K in items), {4: 96, 3: 18})

    def test_damage(self):
        def replay(q, w):
            c = [0, 0, 0]
            for a in w:
                self.assertIn(a, range(1, q + 1))
                y = [v + a for v in c]
                for i, j in combinations(range(3), 2):
                    if y[i] // q == y[j] // q:
                        shift = min(y[i] % q, q - y[j] % q)
                        y[i] -= shift
                        y[j] += shift
                c = sorted(y)
            return c

        problematic = []
        for (i, j), e, q0, smaller, larger in panel("damage"):
            self.assertEqual(
                q0, {(0, 1): [5, 13], (0, 2): [4, 17], (1, 2): [5, 12]}[i, j][e - 1]
            )
            self.assertEqual(len(smaller), q0 - 1)
            problematic += [q for q, _, hit, cert in smaller if hit and cert]
            for q, (left, right) in larger:
                self.assertGreaterEqual(q, q0)
                self.assertEqual(left[2], right[2])
                self.assertNotEqual(left[-1], right[-1])
                self.assertEqual(len(left[0]), len(right[0]))
                c = [1, 2, 3]
                c[i], c[j] = c[j], c[i]
                for w, x, z, y in (left, right):
                    self.assertEqual(
                        [sum(x), sum(a * b**e for a, b in zip(x, c, strict=True))], z
                    )
                    self.assertEqual(replay(q, w), x)
                    self.assertEqual(replay(q, w + [1]), y)
        self.assertEqual(sorted(problematic), [4, 4, 11])

    def test_angles(self):
        A = panel("angles")
        self.assertEqual(len(A["labels"]), 128)
        self.assertTrue(all(not s & t for j, s, t in A["labels"]))
        self.assertEqual(len(panel("mix")["exceptions"]), 102)
        for z in A["reports"]:
            for (train, chosen, bills, *_), attempts in z:
                self.assertEqual(sum(bills[:2]), train)
                self.assertEqual((train, chosen), min((w, p) for p, w in attempts))
            self.assertEqual(len(z[-1][1]), 100)
        self.assertEqual([z[-1][0][0] for z in A["reports"]], [3221, 3074])
        for j, i, k, key, n, lost, (old, new, price), histogram in A["damage"][
            "columns"
        ]:
            self.assertEqual(sum(t for r, t in histogram), 2 * n)
            self.assertEqual(new, 0)
            self.assertTrue(all(r[1] == 1 and r[2] in (1, 3, 5) for r, t in histogram))

    def test_dispatch(self):
        A = panel("dispatch")
        for k, (_, adj, fee) in A["graph"].items():
            self.assertEqual(adj, list(range(5, 10) if int(k) < 5 else range(5)))
            self.assertEqual(fee, 12)
        for (a, raw, H), (b, n, R) in zip(A["frontier"], A["paths"], strict=True):
            self.assertEqual(a, b)
            for h, cost, peak, *rest in H:
                self.assertEqual(cost, min(w + h * i for i, (w, _) in enumerate(raw)))
                self.assertEqual(
                    (cost, peak),
                    min(
                        (
                            z[-1][min(h, len(z[-1]) - 1)][2],
                            z[-1][min(h, len(z[-1]) - 1)][1],
                        )
                        for z in R
                    ),
                )
            for idx, v, _, _, _, _, word, start, mid, end, u, g, adj, P in R:
                self.assertEqual(mid + sum(g[idx:]), v)
                self.assertEqual(
                    [
                        start + mid + end + sum(min(h, y) for y in u + g)
                        for h in range(len(P))
                    ],
                    [pay for h, q, pay in P],
                )
        for extra, a, b, p in A["delays"]:
            self.assertEqual(a[:2], [15 + extra, 26])
            self.assertEqual(b[:2], [16 + extra, 30])
        self.assertEqual(A["old"][-2:], [80, [0]])

    def test_currents(self):
        A = panel("current")
        self.assertEqual([z[2] for z in A["branches"]], [5, 14, 42, 132])
        self.assertEqual([z[2] for z in A["prices"]], [524, 524, 524, 536, 524, 524])
        for w, v, g, obs in A["four"]:
            self.assertEqual(g, w[0] < w[1])
            self.assertEqual(v[0], next((j for j in range(1, 3) if w[j] > w[0]), 3))
            for loss, x, tree in obs:
                if len(loss) <= 1:
                    self.assertEqual(tree, v)
        for p in (3, 4, 5):
            for first in range(p):
                w = (p, *range(first)) + tuple(range(first, p - 1))
                self.assertEqual(currents.term(w, (-2,) + (0,) * (p - 1)), p)


if __name__ == "__main__":
    unittest.main()
