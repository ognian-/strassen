"""Independent witnesses for the LX return tests on flags, galleries and dates."""

import json
import math
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, pairwise, product
from pathlib import Path

BASE = Path(__file__).parent / "artifacts"


def read(name, campaign=60):
    return json.loads((BASE / f"campaign{campaign}" / f"{name}.json").read_text())


def parity_search(panel, missing, absent=()):
    # Direct graph traversal. Connected nonbipartite graphs expose both bits.
    adj = [[] for _ in range(40)]
    for i, j, u in panel:
        if u not in missing and i not in absent and j not in absent:
            adj[i].append(j)
            adj[j].append(i)
    k = next(i for i in range(40) if i not in absent)
    color = {k: 0}
    vertices = [k]
    odd = False
    for a in vertices:
        for b in adj[a]:
            if b not in color:
                vertices.append(b)
                color[b] = 1 - color[a]
            elif color[a] == color[b]:
                odd = True
    return odd and len(color) + len(absent) == 40


class Flags(unittest.TestCase):
    def test_graph(self):
        D = read("renewflags")
        tops = D["points"]
        self.assertEqual(len(tops), 40)
        self.assertEqual(len({(a, b) for a, b, _, _ in D["corners"]}), 240)
        self.assertEqual(D["sums"], [[[9, 0, 18], 480], [[9, 18, 0], 480]])
        self.assertEqual([len(P) for P in D["panels"]], [40, 42, 60, 80])
        for r, P in enumerate(D["panels"]):
            self.assertTrue(all({a, b}.issubset(tops[u][1]) for a, b, u in P))
            for M in combinations(range(40), r):
                self.assertTrue(parity_search(P, M))
            self.assertFalse(parity_search(P, D["cuts"][r][1]))
        for target, p, q, cut in D["mixed"]:
            self.assertIsNone(cut)
            self.assertTrue(parity_search(D["panels"][target - 1], range(q), range(p)))
        broad = D["panels"][2]
        order = [a for a, _, _ in broad[:40]]
        self.assertEqual(len(set(order)), 40)
        self.assertEqual(
            sum((order.index(i) - order.index(j)) % 2 == 0 for i, j, _ in broad), 8
        )

    def test_local(self):
        D = read("renewflags")
        self.assertEqual(len(D["flags"]["bases"]), 160)
        self.assertEqual(sum(t for _, t in D["flags"]["cosets"]), 160 * 324 * 3)
        self.assertEqual(D["flags"]["pairs"], [[2, 6], [4, 36], [8, 24]])
        for t, weights, _ in D["local"]:
            self.assertEqual(sum(weights), 4 if t == 1 else 3 * t)
            words = []
            for x, y, z, c in product(range(2), repeat=4):
                words.append([a ^ b ^ c for a, b in combinations([0, x, y, z], 2)])
            self.assertEqual(
                min(
                    sum(w for a, b, w in zip(u, v, weights, strict=True) if a != b)
                    for u, v in combinations(words, 2)
                ),
                t,
            )
        U = D["generators"]
        self.assertEqual(
            sum(
                (i == 0) ^ (j == 0) ^ (G[i][0] == 0) ^ (G[j][0] == 0)
                for G in U
                for i, j in product(range(40), repeat=2)
            ),
            608,
        )

    def test_two_hidden_laws(self):
        A = read("renewclock")
        for c, b, words, var in A["partial"]:
            for support, expected in [(1, c * b), (3, b), (7, c)]:
                self.assertEqual(
                    sum((-1) ** ((u & support).bit_count()) for u in words),
                    expected * len(words),
                )
            self.assertEqual(Fraction(var), Fraction(1, 1 if b else 3))
        self.assertEqual(
            [(k, f[0], s[0]) for k, f, s in A["sharing"]],
            [(2, [1], [2]), (4, [2], [4]), (16, [6], [9]), (256, [11], [17])],
        )
        for target, expected in [(4, [24, 1, 0]), (5, [24, 0, 0])]:
            self.assertEqual(
                [
                    sum(w[1] != w[target] for w in A["population"] if w[2] == k)
                    for k in (8, 12, 16)
                ],
                expected,
            )

    def test_marked(self):
        data = read("renewclock")
        q = data["marked"]["quadratic"]
        self.assertEqual(
            {min(tuple(b), tuple(1 - z for z in b)) for b in q if sum(b) == 2},
            {(0, 0, 1, 1)},
        )
        self.assertEqual(len(data["marked"]["triples"]), 56)
        self.assertEqual(len(data["marked"]["pairs"]), 24)
        self.assertEqual(data["marked"]["first_two"], [3, 5, 10, 11])
        self.assertEqual(
            [[x[1] for x in rows] for _, rows in data["clock"]],
            [[False, False, True], [False, True, True], [False, True, True]],
        )
        for p, chosen, control, scores in data["marked"]["tests"]:
            p = Fraction(p)
            self.assertEqual(Fraction(chosen[2]), min(Fraction(1, 9), p * 19 / 108))
            self.assertEqual(Fraction(control[2]), p / 2)
            self.assertEqual(
                [Fraction(u) for u in scores], [1 - 3 * p / 4, 1 - p / 2, 1 - p / 4]
            )


def combine(a, b, p):
    return [
        sum(a[i + k] * b[j + 2 * k] for k in (0, 1)) % p
        for i, j in product((0, 2), (0, 1))
    ]


def separate(rows, candidates, p, idx):
    def observation(H, u, v):
        return (
            sum(
                a * x for a, x in zip(H, (b * c for b, c in product(u, v)), strict=True)
            )
            % p
        )

    return sum(
        len({tuple(observation(H, *candidates[i]) for i in S) for H in rows})
        == len(rows)
        for S in combinations(idx, 1)
    )


class Galleries(unittest.TestCase):
    def test_return_to_integer_products(self):
        B = read("renewmotion")["inputs"]
        C = read("renewgalleries")["controls"]
        for panel in read("renewjoint"):
            m, t = panel["m"], panel["t"]
            rec = C[m - 5]
            for p, counts, ambiguous, triangles, remaining, short in panel["results"]:
                self.assertFalse(remaining or short or triangles)
                self.assertTrue(all(u for _, _, u in ambiguous))
                if not p:
                    self.assertEqual(len(ambiguous), 20 if (m, t) == (5, 11) else 0)
                    continue
                self.assertFalse(ambiguous)
                x = min(a[1] for a in rec["results"][0][4] if a[0] == p)
                Y = [10000 * x, -20000, 20000, -10000 * x]
                classes = list(product(range(2 * m), (-1, 1)))

                def value(i, s, step, h, p=p, m=m, rec=rec, Y=Y, t=t, x=x):
                    j = (i + step * ((-1) ** i)) % (2 * m)
                    row = [a + b * x for a, b in rec["thresholds"]["terms"][j]]
                    terms = [
                        (-1) ** j * y + t * s * z for y, z in zip(Y, row, strict=True)
                    ]
                    coeff = [a * b for a, b in product(*B[h])]
                    return sum(a * b for a, b in zip(terms, coeff, strict=True)) % p

                prefix = [[] for _ in classes]
                for k in range(5):
                    for j, (i, s) in enumerate(classes):
                        prefix[j].append(value(i, s, k, 1))
                    collisions = sum(
                        prefix[u] == prefix[v]
                        for u, v in combinations(range(len(classes)), 2)
                    )
                    self.assertEqual(collisions - (12 if m == 6 else 0), counts[k + 1])
                self.assertEqual(
                    len({(value(i, s, 0, 0), value(i, s, -1, 0)) for i, s in classes}),
                    12 if m == 6 else 20,
                )

    def test_motion(self):
        A = read("renewmotion")
        self.assertEqual(
            A["height"], [[1, 16, 0], [2, 64, 0], [3, 256, 0], [4, 576, 1]]
        )
        self.assertEqual([z["visits"] for z in A["panels"]], [3, 2, 2, 1])
        for panel in A["panels"]:
            self.check_moves(panel, A["inputs"])

    def check_moves(self, trial, inputs):
        m = trial["m"]
        x = 2 * math.cos(math.pi / m)
        t = trial["t"] / 10000

        # Direct 2 by 2 real product, independent of the exact ring code.
        def mm(A, B):
            return [
                sum(A[i + k] * B[j + 2 * k] for k in (0, 1))
                for i, j in product((0, 2), (0, 1))
            ]

        H = [[1.0, 0.0, 0.0, 1.0]]
        for i in range(2 * m):
            H.append(mm(H[-1], [1, 0, x, -1] if i % 2 else [-1, x, 0, 1]))

        def reading(loc, p, r):
            a, b, c, d = mm(H[r // 2], H[loc])
            k = r % 2 * 2 - 1
            M = mm(mm([a, b, c, d], [x, -2 + k * t, 2 + k * t, -x]), [d, -b, -c, a])
            u, v = inputs[p]
            row = [q * z for q, z in product(u, v)]
            return sum(q * z for q, z in zip(M, row, strict=True)) / (
                math.hypot(*row) * (a * d - b * c)
            )

        def check(node, clients, step, at, paid):
            if isinstance(node, int):
                self.assertEqual({2 * (j % 2) - 1 for j in clients}, {node})
                return paid
            self.assertLess(step, trial["visits"])
            loc, p, branches = node
            values = {j: reading(loc, p, j) for j in clients}
            groups = [{j for j in clients if (bits >> j) & 1} for bits, _ in branches]
            for u in values.values():
                possible = {
                    j
                    for j in clients
                    if u - 1.0e-11 <= values[j] <= u + 0.002 + 1.0e-11
                }
                self.assertTrue(any(possible <= z for z in groups))
            charge = min((at - loc) % (2 * m), (loc - at) % (2 * m))
            return max(
                check(q, z, step + 1, loc, paid + charge)
                for z, (_, q) in zip(groups, branches, strict=True)
            )

        for tag, node in trial["feedback"].items():
            if node is not None:
                used = check(node, set(range(4 * m)), 0, 0, 0)
                if tag.isdecimal():
                    self.assertLessEqual(used, int(tag))
        if m == 5 and trial["t"] == 11:
            self.assertTrue(trial["feedback"]["2"])
            self.assertIsNone(trial["feedback"]["walk"])
            for a, b in combinations(range(20), 2):
                i, j = a // 2, b // 2
                compatible = all(
                    abs(reading(k, 0, a) - reading(k, 0, b)) <= 0.002 for k in (0, 9)
                )
                self.assertEqual(
                    compatible, (a + b) % 2 == 1 and (i - j) % 10 in (2, 8)
                )
        for calls in trial["fixed"]:
            for i, j in product(range(0, 4 * m, 2), range(1, 4 * m, 2)):
                self.assertTrue(
                    any(
                        abs(reading(a, p, i) - reading(a, p, j)) > 0.002
                        for a, p in calls
                    )
                )

    def test_integer_height(self):
        A = read("renewgalleries")
        allowed = []
        for C in A["controls"]:
            for t in (11, 31):
                for p in (59, 61):
                    r = min(row[1] for row in C["results"][0][4] if row[0] == p)
                    Y = [(10000 * r) % p, -20000 % p, 20000 % p, -10000 * r % p]
                    out = []
                    for j, K in enumerate(C["thresholds"]["terms"]):
                        U = [(a + b * r) % p for a, b in K]
                        out.extend(
                            tuple(
                                ((-1) ** j * y + sgn * t * z) % p
                                for y, z in zip(Y, U, strict=True)
                            )
                            for sgn in (1, -1)
                        )
                    allowed.append((p, set(out)))
        counts = []
        for h in range(1, 5):
            V = [
                (i, j)
                for i in range(h + 1)
                for j in range(-h, h + 1)
                if math.gcd(i, j) == 1 and (i > 0 or j > 0)
            ]
            cnt = 0
            for x, y in product(V, repeat=2):
                row = [a * b for a, b in product(x, y)]
                if all(
                    len(
                        {
                            sum(xi * yi for xi, yi in zip(row, D, strict=True)) % p
                            for D in bank
                        }
                    )
                    == len(bank)
                    for p, bank in allowed
                ):
                    cnt += 1
            counts.append(cnt)
        self.assertEqual(counts, [0, 0, 0, 6])
        self.assertEqual(counts, A["heights"]["common"][0][1])

    def test_both_primes(self):
        A = read("renewgalleries")
        for control, m in zip(A["controls"], (5, 6), strict=True):
            for q in control["results"]:
                t, size, _, _, reductions = q
                for p, x, u, v, w in reductions:
                    S = [-1, x, 0, 1]
                    T = [1, 0, x, -1]
                    M = [1, 0, 0, 1]
                    reps = []
                    for j in range(2 * m):
                        M = [a % p for a in M]
                        self.assertEqual(
                            M, [(c + x * d) % p for c, d in control["chambers"][j]]
                        )
                        i, r, s, l = M
                        V = [l, -r, -s, i] if j % 2 == 0 else [-l, r, s, -i]
                        for delta in (t, -t):
                            Y = [10000 * x, -20000 + delta, 20000 + delta, -10000 * x]
                            reps.append(combine(M, combine(Y, V, p), p))
                        M = combine(M, S if j % 2 == 0 else T, p)
                    self.assertEqual(len(set(map(tuple, reps))), u)
                    self.assertEqual((v, w), (reps[4][0], reps[-4][0]))
                    if t and p == 11:
                        self.assertEqual(u, 2 if t == 11 else size)
                    if m == 5 and t == 31 and (p, x) in ((59, 26), (61, 18)):
                        winners = [
                            i for i in range(64) if separate(reps, A["bank"], p, [i])
                        ]
                        self.assertEqual(len(winners), 8 if p == 59 else 26)
                        if p == 59:
                            first = winners
                        else:
                            self.assertTrue(set(first).isdisjoint(winners))

    def test_precision(self):
        A = read("renewgalleries")
        for C, m in zip(A["controls"], (5, 6), strict=True):
            x = 2 * math.cos(math.pi / m)
            lines = [[a + b * x for a, b in R] for R in C["thresholds"]["terms"]]
            gap = min(
                max(abs(lines[i][k] + lines[j][k]) for k in (1, 2))
                for i, j in product(range(2 * m), repeat=2)
                if i % 2 == j % 2
            )
            self.assertAlmostEqual(gap, 1 if m == 6 else x - 1)
            if m == 5:
                lo, hi, d = C["thresholds"]["optimum"]

                def excess(t, d=d, x=x):
                    y = t / d
                    return (1 + x / 2) * y - x / 2 - math.sqrt(1 - y * y)

                self.assertLess(excess(lo), 0)
                self.assertGreater(excess(hi), 0)
        costs = [(m, t, P["2"]["real"][0][0]) for m, t, P, _ in A["ledgers"]]
        self.assertEqual(
            costs, [(5, 11, None), (5, 31, None), (6, 11, None), (6, 31, [1])]
        )


def required(p, C, reserve, b):
    active = [set(p[i::3]) for i in range(3)]
    m = active[b]
    possible = 0 if reserve == "none" else C - len(m) + int(reserve == "plus one")
    pending = (active[b - 1] & active[(b + 1) % 3]) - m
    return len(set(p)) + max(0, len(pending) - possible)


class Dates(unittest.TestCase):
    def test_four_load_lower(self):
        # A cheaper reply under hidden order needs exactly four labels.
        # With one start each they are either single-mode or used in all three.
        old = read("sharedlengths", 59)
        grid = old["grid"]
        self.assertEqual(old["menus"][2][0], 633288)
        partitions = []
        for size in range(1, 10):
            for cells in combinations(range(12), size):
                if len({c % 3 for c in cells}) == 2:
                    continue
                partitions.append((sum(1 << j for j in cells), cells))
        cheapest = [min(a[j] for a in grid if a[j] >= 0) for j in range(12)]
        delta = 633288 - sum(cheapest)
        offered = [[] for _ in cheapest]
        reduced = [
            [x - y if x >= 0 else delta for x, y in zip(row, cheapest, strict=True)]
            for row in grid
        ]
        viable = [[r for r in reduced if r[j] < delta] for j in range(12)]
        for mask, cells in partitions:
            i = cells[0]
            slack = min(sum(r[j] for j in cells) for r in viable[i])
            if slack < delta:
                active = sum(1 << (4 * m) for m in {j % 3 for j in cells})
                offered[i].append((mask, slack, active))

        def cheap(X, k, b, active):
            if active & 0x444:
                return False
            if not k or not X:
                return not X
            return any(
                cheap(X ^ Y, k - 1, b - z, active + credit)
                for Y, z, credit in offered[(X & -X).bit_length() - 1]
                if Y & X == Y and z < b
            )

        self.assertFalse(cheap(4095, 4, delta, 0))

    def test_payments(self):
        A = read("renewdates")
        B = read("renewphysical")
        grid = read("sharedlengths", 59)
        pairs = list(combinations(grid["widths"], 2))
        old = {
            (i, j): (z, h[0])
            for i, j, z, _, h, _ in read("calibrationsmenus")["witness"]
        }
        body = {}
        n = read("pascaldata", 54)
        for f, i, a, b, z, d, W, _ in B["body"]:
            self.assertEqual((a, b), pairs[i])
            self.assertEqual(sum(t[0] for t in W), n[f][2])
            self.assertTrue(all(t[0] in (a, b) for t in W[:-1]))
            self.assertEqual(
                z,
                8
                + sum(
                    4 + 8 * ((h * (u + v) + 22 * k + 63) // 64) for h, _, u, v, k in W
                ),
            )
            self.assertEqual(z, grid["grid"][i][f])
            if (f, i) in old:
                self.assertEqual((z, d), old[f, i])
            body[f, i] = z
        self.assertEqual(len(body), 105)
        for i, p in enumerate(A["witnesses"]):
            self.assertEqual(
                B["totals"][i][0], sum(body[j, k] for j, k in enumerate(p["plan"]))
            )
            for order, files, loads, fields, turn in p["orders"]:
                self.assertEqual(order, [files[r] % 3 for r in (0, 4, 8)])
                self.assertEqual(sum(loads), required(p["plan"], 4, "none", order[1]))

                def count(xs, plan=p["plan"]):
                    return [
                        sum(
                            x != y
                            for x, y in zip(pairs[plan[a]], pairs[plan[b]], strict=True)
                        )
                        for a, b in pairwise(xs)
                    ]

                self.assertEqual(count(files), fields)
                self.assertEqual(count(files[:4] + files[4:8][::-1] + files[8:]), turn)
        for row in A["tables"]:
            C, r = row["cap"], row["reserve"]
            for tilt in row["middle"]:
                for k, l, z, i in tilt["front"]:
                    w = A["witnesses"][i]
                    self.assertEqual(B["totals"][i][0], z)
                    self.assertLessEqual(max(map(len, w["dates"])), C)
                    self.assertEqual(k, len(set(w["plan"])))
                    self.assertEqual(
                        l, max(required(w["plan"], C, r, m) for m in tilt["modes"])
                    )

    def test_unsupported(self):
        A = read("renewdates")
        known = A["tables"][6]["middle"]
        self.assertEqual(
            [next(c for c in m["loads"] if c[0] == 5) for m in known[:4]],
            [
                [5, 633100, "76", "72", False],
                [5, 633100, "76", "72", False],
                [5, 633116, "80", "68", False],
                [5, 633124, "74", "82", True],
            ],
        )
        for r in A["tables"]:
            count = Counter()
            for k, l in product(range(1, 13), repeat=2):
                v = [
                    min(z for a, b, z, _ in m["front"] if a <= k and b <= l)
                    for m in r["middle"]
                ]
                if v[0] == v[1] == v[2] == v[3]:
                    count[1] += 1
                elif any(
                    v[i] == v[j] == v[s]
                    for s, (i, j) in enumerate(combinations(range(3), 2), 4)
                ):
                    count[2] += 1
                else:
                    count[3] += 1
            self.assertEqual([count[i] for i in (1, 2, 3)], r["messages"]["counts"])
        self.assertEqual(A["tables"][9]["messages"]["counts"], [102, 37, 5])


if __name__ == "__main__":
    unittest.main()
