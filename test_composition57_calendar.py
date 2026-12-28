"""Independent checks for the LVII return-calendar assessment."""

import json
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd, lcm, prod
from unittest import TestCase

from composition.lvii_pilot import boundary, calendar, loops
from composition.lvii_pilot.__main__ import ARCHIVE


class Walk:
    """A stream of return flags, with no point table and a separate cost meter."""

    def __init__(self, base, n):
        points = [base] + [object() for _ in range(n - 1)]
        self.edges = dict(zip(points, points[1:] + points[:1]))
        self.count = 0

    def __getitem__(self, x):
        self.count += 1
        return self.edges[x]


class Calendars(TestCase):
    def test_blind_actions(self):
        for N, actions, after in ((36, 1, 1), (60, 2, 1), (70, 2, 2)):
            clock = calendar.Clock(N, seed=N)
            panel = calendar.layer_panel(clock)
            self.assertEqual(len(panel["atom_images_preserving_table"]), actions)
            self.assertEqual(panel["after_triangle"], after)
            self.assertEqual(panel, calendar.layer_panel(calendar.Clock(N)))

        c = calendar.Clock(60)
        values = {a: d for d, a in c.layer.items()}
        table = c.relation()
        self.assertEqual(sum(map(len, table.values())), 250)
        (exchange,) = [
            f
            for f, ok in calendar.relabellings(calendar.principal_sets(table), table)
            if ok and f[c.layer[3]] == c.layer[5]
        ]
        image = {m: values[exchange[a]] for m, a in c.layer.items()}
        self.assertEqual(image[3] + image[3], image[6])
        self.assertNotEqual(image[2] + image[3], image[5])

    def test_incomplete(self):
        # The projection to the two endpoints coincides with the 2-board.
        def reduced(N):
            clock = calendar.Clock(N)
            table = clock.relation()
            return [
                clock.layer[c] in table[clock.layer[a], clock.layer[b]]
                for a, b, c in product((1, N), repeat=3)
            ]

        self.assertEqual(reduced(2), reduced(4))
        c = calendar.Clock(4)
        self.assertIn(c.layer[2], c.relation()[c.layer[4], c.layer[4]])
        self.assertEqual(calendar.interval_panel(64)["symmetries"], 60480)

    def test_flag_only_cost(self):
        base = object()
        for m, n, r in product(range(1, 10), repeat=3):
            a, b, c = [Walk(base, d) for d in (m, n, r)]
            self.assertEqual(calendar.is_sum(base, a, b, c), m + n == r)
            self.assertEqual(a.count + b.count + c.count, 2 * min(m + n, r))
            a, b, c = [Walk(base, d) for d in (m, n, r)]
            self.assertEqual(calendar.is_product(base, a, b, c), m * n == r)
            steps = min(m * n, r)
            self.assertEqual((a.count, b.count, c.count), (steps // n, steps, steps))

    def test_quotient(self):
        c = calendar.Clock(12)
        for i, j, k in product(range(12), repeat=3):
            m, n, r = c.orders[i], c.orders[j], c.orders[k]
            subgroup = {c.translations[(z * j) % 12][c.zero] for z in range(n)}
            predicate = calendar.quotient_product(
                c.zero, c.translations[i], c.translations[k], r % n == 0, subgroup
            )
            self.assertEqual(predicate, m * n == r)
        # Without inclusion, first hit is r/gcd(n,r), not r/n.
        self.assertTrue(
            calendar.quotient_product(
                c.zero,
                c.translations[4],
                c.translations[2],
                True,
                {c.translations[i][c.zero] for i in (0, 3, 6, 9)},
            )
        )
        self.assertNotEqual(3 * 4, 6)

    def test_totals(self):
        saved = json.loads((ARCHIVE / "calendar.json").read_text())["clocks"]
        total = 0
        for ns, row in saved.items():
            n = int(ns)
            sizes = Counter(Fraction(x, n).denominator for x in range(n))
            counts = row["durations"]
            self.assertEqual(counts["point_triples"], n**3)
            total += n**3
            for key, op in (("sum_true", int.__add__), ("product_true", int.__mul__)):
                self.assertEqual(
                    counts[key],
                    sum(
                        sizes[a] * sizes[b] * sizes[op(a, b)]
                        for a, b in product(sizes, repeat=2)
                    ),
                )
        self.assertEqual(total, 605656)

    def test_distributed_choices(self):
        for a, b, c in ((2, 1, 3), (3, 4, 3), (1, 3, 2), (4, 1, 1)):
            A, B, C = [[x for x in range(n) if gcd(n, x) == 1] for n in (a, b, c)]
            left = {
                (r, tuple(x for x, _ in seq), tuple(y for _, y in seq))
                for r in C
                for seq in product(product(A, B), repeat=c)
            }
            right = {
                (r, s, xs, ys)
                for r, s in product(C, repeat=2)
                for xs in product(A, repeat=c)
                for ys in product(B, repeat=c)
            }
            self.assertEqual(len(right), len(C) * len(left))
            self.assertEqual(left, {(r, xs, ys) for r, s, xs, ys in right if r == s})
            letters = ("A" * a + "B" * b) * c
            expanded = "A" * (a * c) + "B" * (b * c)
            self.assertEqual(len(letters), len(expanded))
            if c > 1:
                self.assertEqual(
                    next(
                        i
                        for i, (x, y) in enumerate(zip(letters, expanded), 1)
                        if x != y
                    ),
                    a + 1,
                )

    def test_average_lattices(self):
        N = 12
        for s in (1, 2, 3, 4, 6, 12):
            basis = [[s] + [0] * 11] + [
                [int(j == i) - int(j == 0) for j in range(N)] for i in range(1, N)
            ]
            for m in (1, 2, 3, 4, 6, 12):
                projected = [
                    [
                        Fraction(sum(x[(j + k * (N // m)) % N] for k in range(m)), m)
                        for j in range(N)
                    ]
                    for x in basis
                ]
                D = lcm(*(v.denominator for col in projected for v in col))
                self.assertEqual(D, m if m < N else N // s)
                self.assertTrue(all(sum(col) * D % s == 0 for col in projected))


class Boundaries(TestCase):
    def test_closed_form(self):
        cases = {
            36: ((2, 2), (3, 2)),
            60: ((2, 2), (3, 1), (5, 1)),
            70: ((2, 1), (5, 1), (7, 1)),
        }
        for N, axes in cases.items():

            def local(p, i, j):
                if i != j or i == 0:
                    return 1
                if p == 2:
                    return 1 if i == 1 else 2 * (i - 1)
                return 2 * i + int(p >= 5)

            predicted = prod(
                sum(local(p, i, j) for i, j in product(range(h + 1), repeat=2))
                for p, h in axes
            )
            panel = boundary.boundary_panel(calendar.Clock(N))
            self.assertEqual(panel["tree_types"], predicted)
            # Direct orbit count by averaging the number of ordered pairs fixed.
            fixed = [gcd(u - 1, N) ** 2 for u in range(N) if gcd(u, N) == 1]
            self.assertEqual(panel["unrestricted_types"] * len(fixed), sum(fixed))
            self.assertEqual(panel["types_by_fixed_observer_order"][N], N**2)

    def test_shared_slots(self):
        self.assertEqual(boundary.prime_panel(11), [3, 7, 10])
        self.assertEqual(boundary.primitive()["signed_reading"], 1)
        self.assertEqual(boundary.mixed_population()["hits_on_both"], [1, 0])
        x = Fraction(1, 35)
        profiles = [
            [
                ((x - Fraction(y, 35)).denominator, (x + Fraction(y, 35)).denominator)
                for y in ys
            ]
            for ys in ((6, 2), (16, 27))
        ]
        self.assertEqual(profiles, boundary.mixed_population()["populations"])

    def test_first_branch(self):
        data = boundary.closure_records()
        a, b = [[Fraction(x, 210) for x in row] for row in data["points"]]
        self.assertEqual(sum(a) % 1, 0)
        self.assertEqual(sum(b) % 1, Fraction(4, 5))
        self.assertEqual([(2 * r[1] + r[2]).denominator for r in (a, b)], [7, 35])

        def tags(row):
            return [
                (x.denominator, y.denominator, (x + y).denominator, (x - y).denominator)
                for x, y in combinations(row, 2)
            ]

        self.assertEqual(tags(a), tags(b))
        edges = tuple(combinations((2, 3, 5, 7, 11), 2))
        for size in range(1, 5):
            for subset in combinations(edges, size):
                deg = Counter(i for edge in subset for i in edge)
                self.assertTrue(1 in deg.values() or set(deg.values()) == {2})

    def test_second_loop(self):
        data = boundary.second_loop()
        a, b = [[Fraction(x, 462) for x in row] for row in data["points"]]
        self.assertEqual(sum(a) % 1, 0)
        self.assertEqual(sum(b) % 1, Fraction(2, 11))
        self.assertEqual([(3 * r[0] - r[1]).denominator for r in (a, b)], [2, 22])
        for i, j in combinations(range(5), 2):
            for u, v in product(range(-2, 3), repeat=2):
                self.assertEqual(
                    (u * a[i] + v * a[j]).denominator, (u * b[i] + v * b[j]).denominator
                )


class Loops(TestCase):
    def test_sharp_costs(self):
        for p, row in loops.chain_panel().items():
            self.assertEqual(row["cycles"], 2 * row["gates"] - row["variables"] + 1)
            self.assertLess(2 ** (row["cycles"] - 2) + 1, p)
            self.assertGreaterEqual(2 ** (row["cycles"] - 1) + 1, p)

    def test_tight_support(self):
        self.assertEqual(
            loops.exceptional_panel(),
            {
                "slot_patterns": 261,
                "sign_patterns": 2088,
                "simultaneously_viable": 1656,
            },
        )
        result = loops.matching_panel()
        self.assertEqual(sum(result["odd_by_cycles"].values()), 1688)
        self.assertEqual(result["largest_odd_by_cycles"][3], 5)

    def test_tight_case_by_direct_sums(self):
        # On the four rows split off the four leaves. Match the sums from
        # those leaves to the opposite of the four shared contributions.
        # All six edge signs vary, without row-sign normalization.
        units = range(1, 7)
        signs = (-1, 1)

        @cache
        def leaf_sums(ports, s, t):
            sums = set()
            for a, b, c, d in product(units, repeat=4):
                if (a + s * b) % 7 and (c + t * d) % 7:
                    row = [0] * 4
                    for j, v in zip(ports, (a, b, c, d)):
                        row[j] -= v
                    sums.add(tuple(r % 7 for r in row))
            return sums

        checked = good = 0
        edges = tuple(combinations_with_replacement(range(4), 2))
        for shared in combinations_with_replacement(edges, 4):
            reach = {0}
            for _ in range(3):
                reach |= {
                    j for edge in shared if reach.intersection(edge) for j in edge
                }
            count = Counter(j for edge in shared for j in edge)
            if len(reach) < 4 or max(count.values()) > 3:
                continue
            leaves = sorted((Counter({i: 3 for i in range(4)}) - count).elements())
            for weights in product(signs, repeat=4):
                targets = set()
                for triple in product(units, repeat=3):
                    row = [0] * 4
                    for (i, j), v, s in zip(shared, (1, *triple), weights):
                        row[i] += v
                        row[j] += v * s
                    targets.add(tuple(r % 7 for r in row))
                for i, j, k in ((1, 2, 3), (2, 1, 3), (3, 1, 2)):
                    ports = (leaves[0], leaves[i], leaves[j], leaves[k])
                    for s, t in product(signs, repeat=2):
                        good += not targets.isdisjoint(leaf_sums(ports, s, t))
                        checked += 1
        proof = loops.exceptional_panel()
        self.assertEqual(checked, 8 * proof["sign_patterns"])
        self.assertEqual(good, 8 * proof["simultaneously_viable"])

    def test_missed_lifts_at_three(self):
        actual = loops.primary_panel(3)
        self.assertEqual(actual["false_negatives"], [(9, 9, 9, 1, 3), (9, 9, 9, 3, 1)])
        self.assertEqual(len(actual["false_positives"]), 3)
        for x, y in ((1, 7), (7, 1)):
            orders = tuple(
                Fraction(t, 9).denominator for t in (x, y, x + y, 2 * x + y, x + 2 * y)
            )
            self.assertIn(orders, actual["false_negatives"])
        for p in (5, 7):
            self.assertEqual(
                loops.primary_panel(p),
                {
                    "realized": 18,
                    "false_positives": [],
                    "false_negatives": [],
                },
            )
