"""Independent finite checks for the timing, windows and paid turns of LVIII."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product
from math import comb
from unittest import TestCase

from composition.fiftyeight import previewlap as lap
from composition.fiftyeight import previewmirror as mirror
from composition.fiftyeight import previewphase as phase
from composition.fiftyfive import turnboard
from composition.fiftyseven import aheadjoint
from composition.fiftyseven._runio import price
from composition.fiftysix.twothirds import DIG, VEL
from composition.fortyseven.common import past


def literal(w):
    n = len(w)
    return [sum(DIG[w[(i + j) % n]] << j for j in range(n)) for i in range(n)]


def intervals(a, t):
    return sorted((a + a)[i : i + t] for i in range(len(a)))


def autocorrelation(w):
    return [
        sum(VEL[w[j]].conjugate() * VEL[w[(j + t) % len(w)]] for j in range(len(w)))
        for t in range(len(w))
    ]


def boards():
    lists, _ = turnboard.board()
    centres = defaultdict(set)
    for j, L in enumerate(lists):
        for x in L:
            centres[x].add(j)
    return centres


class Preview(TestCase):
    def test_windows(self):
        a, b, _ = past(58, "previewlap")["thirty"]
        self.assertEqual(intervals(literal(a), 14), intervals(literal(b), 14))
        self.assertNotEqual(intervals(literal(a), 15), intervals(literal(b), 15))
        self.assertEqual(autocorrelation(a), autocorrelation(b))
        for p in (9, 10, 11, 12, 13, 14, 17, 18, 19, 20, 34, 41):
            m = lap.length(p) - int(p == 10)
            w, v = [lap.letters(p, q) for q in lap.masks(p)[:2]]
            self.assertEqual(autocorrelation(w), autocorrelation(v))
            self.assertEqual(w[-1], v[-1])
            x, y = literal(w), literal(v)
            self.assertEqual(intervals(x, m - 1), intervals(y, m - 1))
            self.assertNotEqual(intervals(x, m), intervals(y, m))
            self.assertEqual(Counter(w), Counter({c: p for c in DIG}))

    def test_chronological(self):
        for p in range(9, 14):
            M = [sum(1 << j for j in m) for m in lap.masks(p)]
            ret = lap.schedule(p)
            top = (1 << p) - 1
            n = min(
                bits.bit_count()
                for bits in range(top + 1)
                if len({v & bits for v in M}) == 2 * p
            )
            self.assertEqual(n, p - len(ret["omitted"]))

            @cache
            def depth(active, j, p=p):
                if len(active) <= 1:
                    return 0
                if j == p:
                    return p + 1
                skip = depth(active, j + 1)
                low, high = (
                    tuple(t for t in active if not t >> j & 1),
                    tuple(t for t in active if t >> j & 1),
                )
                return min(skip, 1 + max(depth(low, j + 1), depth(high, j + 1)))

            self.assertEqual(depth(tuple(M), 0), ret["adaptive"])

    def test_late_arcs(self):
        for p in [201, 206, 211, 219, 224]:
            for args in lap.parameters(p):
                g, t, s, Y, _ = args
                P = p + t
                X = P - 3 * t - Y
                a = p - s - X
                L = lap.length(p) - 1
                components = [{k} for k in range(P)]
                for start, u, l in [(a, p - s, L - p + s), (Y, 0, L - p + t - s)]:
                    for j in range(l):
                        i = (start + j) % P
                        z = (u + j) % P
                        if components[i] != components[z]:
                            C = components[i] | components[z]
                            for k in C:
                                components[k] = C
                labels = [min(x) for x in components]
                seq = [labels[j % P] for j in range(P + p - s)]
                seq.extend(labels[(a + j) % P] for j in range(p - t + s))
                parts = [Counter(seq[k::g]) for k in range(g)]
                row = lap.summarize(p, args)
                if row is None:
                    self.assertLess(sum(len(C) > 1 for C in parts), 2)
                else:
                    for b in row:
                        self.assertIn(
                            tuple(sorted(b)), [tuple(sorted(C.values())) for C in parts]
                        )

    def test_complement(self):
        for k in [5, 6, 9, 13, 17, 21, 25, 29, 53, 181]:
            w = mirror.paired(k)
            self.assertEqual(
                sum(x << i for i, x in enumerate(w)) % (2 << k), (1 << k) - 1
            )
            self.assertEqual(w[0] % 8, 1)
            self.assertEqual(w[1] % 4, 1)
            if k <= 13:
                a = [
                    sum(x << i for i, x in enumerate(w) if z >> i & 1) % (2 << k)
                    for z in range(1 << k)
                ]
                b = [0] * len(a)
                for i, x in enumerate(a):
                    b[x % len(a)] = i
                for vec, d in ((a, k - 2), (b, k - 3)):
                    for i in range(k):
                        for t in range(len(a)):
                            if t >> i & 1:
                                vec[t] ^= vec[t ^ (1 << i)]
                    self.assertLessEqual(
                        max(j.bit_count() for j, c in enumerate(vec) if c), d
                    )
        F = past(58, "previewmirror")["new"]
        self.assertNotEqual(F["second"][0], F["second"][1])
        self.assertEqual(F["k"], 181)
        u = v = 0
        for x, y in zip(F["walks"]["x"][::-1], F["walks"]["y"], strict=True):
            value = 182 - int(x) - int(y) + v - 2 * u
            self.assertEqual(value % 2, 0)
            u, v = v, value // 2
        self.assertEqual((u, v), (0, 0))

    def test_nested(self):
        centres = boards()
        J, _, U, _ = aheadjoint.book()
        groups = defaultdict(list)
        for t, k in U.items():
            groups[k].append(t)
        self.assertEqual(len(groups), 1430)
        data = past(58, "previewbook")
        for s, plan in enumerate(data["refinements"]):
            witness = {j: (clique, V) for j, clique, V in plan["partial"]}

            def adjacent(a, b):
                return bool(centres[J[a]] & centres[J[b]])

            cnt = 0
            for j, g in groups.items():
                vertices = {v[s] for v in g}
                clique, V = witness.get(j, ([next(iter(vertices))], [sorted(vertices)]))
                self.assertEqual(len(V), len(clique))
                self.assertTrue(set(clique) <= vertices)
                self.assertTrue(all(adjacent(a, b) for a, b in combinations(clique, 2)))
                self.assertFalse(
                    any(adjacent(a, b) for row in V for a, b in combinations(row, 2))
                )
                self.assertEqual(sorted(vertices), sorted(i for row in V for i in row))
                cnt += len(V)
            self.assertEqual(cnt, 1667 + s)
        self.assertEqual((57456 - 29 * 1430 + 10) // 11, 1454)

    def test_rare_equalities(self):
        data = past(58, "previewseam")
        C = boards()
        force = set(map(tuple, data["equalities"]))
        self.assertEqual(len({v for row in force for v in row}), 27)
        self.assertTrue(C[454] & C[466])
        for rows, v in zip(data["forced"], [466, 454], strict=True):
            self.assertEqual(len(rows), 38)
            D = [set().union(*(C[x] for x in q)) for q in rows]
            self.assertTrue(all(a & b for a, b in combinations(D, 2)))
            self.assertTrue(all(len(t) == 1 or tuple(t) in force for t in rows))
            self.assertEqual(
                [v in q for q, M in zip(rows, D, strict=True) if not C[177] & M], [True]
            )

    def test_directories(self):
        C = past(58, "previewmarker")
        index = {x: (j, v) for j, b in enumerate(C["columns"]) for v, x in enumerate(b)}
        for s, D in enumerate(C["obstructions"], 1):
            rules = defaultdict(lambda: [[], []])
            M = D["requests"]
            self.assertEqual(len(M), 246 * s - 1)
            for i, words in enumerate(M):
                for j, x in enumerate(words):
                    if x:
                        k, v = index[x]
                        rules[j % s, k][v].append(i)
            expected = {tuple(sorted((i, (i + 1) % len(M)))) for i in range(len(M))}
            got = {
                tuple(sorted(edge))
                for sets in rules.values()
                for edge in product(*sets)
            }
            self.assertEqual(expected, got)
        for rows in C["late"]:
            for a, b, n, (_ids, one, all_labels, plans) in rows:
                answers = list(map(set, plans.values()))
                self.assertEqual(a, len(one))
                self.assertEqual(set.union(*answers), set(all_labels))
                self.assertEqual(b, len(all_labels))
                self.assertTrue(all(set(one) & D for D in answers))
                self.assertFalse(
                    any(
                        all(set(P) & D for D in answers)
                        for P in combinations(all_labels, a - 1)
                    )
                )

    def test_phases(self):
        A = past(58, "previewphase")
        for d in A["prices"].values():
            f, g = d["reset"][2]
            self.assertEqual(len(f) - len(g), 6)
            a, b = d["last"]["heads"]
            w = min((a, b), key=len)
            feasible = []
            for j in range(8):
                r = "1" * j + w
                emitted = r[: len(r) // 8 * 8]
                if all(("1" * j + t).startswith(emitted) for t in (a, b)):
                    feasible.append(j)
            self.assertEqual(feasible, d["last"]["gain_phases"])
        self.assertEqual(A["paid_pairs"][1][1], 2)
        D = A["prices"]["square_mixed"]
        F, G = D["reset"][2], D["last"]["gain_phases"]
        self.assertEqual(phase.choices(F, G, 2, 3, 0, 1), [[92, 2, 1, 0, 1, 6]])
        self.assertEqual(phase.choices(F, G, 2, 3, 0, 1, date=1), [[91, 2, 1, 1, 0, 5]])
        for n in range(20):
            costs = [0]
            for i in range(1, n + 1):
                costs.append(
                    min(
                        costs[i - w]
                        + min(price(9, 256**w - 1, w, j) for j in range(10))
                        for w in (1, 2, 4)
                        if w <= i
                    )
                )
            self.assertEqual(costs[-1], 10 * n - 5 * (n // 4) - int(n % 4 >= 2))

    def test_shared_order(self):
        A = past(58, "previeworder")
        self.assertEqual(sum(A["assignment"].values()), 1680)
        fees = sorted({Q(x) for M in A["menus"] for H in M for x, *_ in H})
        self.assertTrue(set(fees) <= {Q(r[0]) for r in A["fees"]})
        for x, a, b, c, h in A["fees"]:
            p = Q(x)
            self.assertEqual(Q(c) - Q(a) - Q(b), Q(h))
            self.assertEqual(Q(h) > 0, p > 0)
            for i, scheduled in enumerate((a, b, c)):
                actual = sum(min(k + t * p for _, k, t, _ in m[i]) for m in A["menus"])
                actual += 1680 * 18 * (1 + (i == 2))
                self.assertEqual(actual, Q(scheduled))
        self.assertEqual(max(Q(t[-1]) for t in A["fees"]), Q(457, 2))

    def test_turn_counts(self):
        A = past(58, "previewturn")
        self.assertEqual(len(A["paths"]), 8)
        for m, n, c in A["series"]:
            self.assertEqual(n, comb(2 * m, m) ** 3)
            self.assertEqual(Q(c), Q(m, 2 * (2 * m - 1)) ** 3)
        f = Counter()
        for u, _, path in A["paths"]:
            p = list(map(tuple, path[:-1]))
            self.assertEqual(len(p), 15)
            self.assertEqual(len(set(p)), 12)
            direct = [(0, 0), (1, 0), (1, 1)]
            v = [
                sum(
                    x == p[j]
                    and p[j - 1] == direct[i - 1]
                    and p[(j + 1) % 15] != direct[(i + 1) % 3]
                    for j in range(15)
                )
                for i, x in enumerate(direct)
            ]
            self.assertEqual(v, u)
            f[tuple(v)] += 1
        self.assertEqual(len(f), 4)

    def test_hidden_zero_period(self):
        import numpy as np

        from composition.fiftyseven._runio import L, grammar

        D = past(58, "previewprice")
        S, A = grammar(L)
        self.assertEqual(len(S), 16)
        C = {}
        for w in (1, 2, 4):
            M = np.full((16, 16), 18 if w == 1 else 10**6, dtype=np.int32)
            if w == 1:
                np.fill_diagonal(M, 17)
            for i, (_, q) in enumerate(S):
                for j, u in enumerate(A[i]):
                    M[i, u] = min(M[i, u], 2 * price(q, 0, w, j))
            C[w] = M
        T = [np.full((16, 16), 10**6, dtype=np.int32)]
        np.fill_diagonal(T[0], 0)
        first, length, gain = D["zero_start_period_gain"]
        # Prepend the first record rather than appending the last.
        for n in range(1, first + length + 1):
            T.append(
                np.minimum.reduce(
                    [
                        (C[w][:, :, None] + T[n - w][None, :, :]).min(axis=1)
                        for w in C
                        if w <= n
                    ]
                )
            )
        for j in range(4):
            self.assertTrue(np.all(50 * (T[-1 - j] - T[-1 - j - length]) == gain))
        i, j = D["closure"]
        self.assertLessEqual(D["offset_size"][j][0], D["offset_size"][i][0])
        self.assertEqual(D["zero_rounds"], [2] * j)

    def test_notice(self):
        # Reconstruct the date-two fixed point directly from bit strings.
        # Enumerate parses of each literal suffix, retaining crossings.
        from composition.fiftyfour._lagproof import word
        from composition.liv_pilot.frames import G, change

        data = past(58, "previewsquare")
        D = data["line"]
        self.assertEqual(
            Q(D["upper"]), Q(18, 5) + Q(D["layers"][-1][1], 5 * 5 * len(D["layers"]))
        )
        self.assertLess(Q(D["upper"]), Q(18, 5))
        for row in data["commitment"]:
            w = row["width"]
            self.assertEqual(len(row["checks"]), 72)
            for q, r, h in row["checks"]:
                shortest = min(price(q, 0, w, j) for j in range(10))

                later = row["following"]
                pending = max(0, (shortest + r + later) % 8 - later)
                self.assertEqual(h, shortest - pending)
                self.assertGreaterEqual(h, 5 + w)
        orbit = data["orbit"]
        states = [tuple(v) for v in data["states"]]
        change_id = [[states.index(change(G, s, j)) for j in range(10)] for s in states]
        date2 = data["certificates"][1]
        self.assertEqual(
            (date2["notice"], date2["rate"], date2["repeat"]), (2, "18/5", [4, 5])
        )
        a, b = date2["potential"]

        def pay(i, records):
            return min(
                5 * len(word(states[i][1], True, tuple(record), j)) + values[t]
                for record, values in records
                for j, t in enumerate(change_id[i])
            )

        for p, x in enumerate(orbit):
            opts = []
            for extra in [0, 1]:
                data = [0, 0, 0, x] + ([orbit[(p + 1) % 4]] if extra else [])
                n = len(data)
                t = (p + extra + 1) % 4
                delta = 18 * n + 5 * (5 + 4 * extra)
                history = {
                    n: [v - delta for v in a[t]],
                    n + 1: [v - delta for v in b[t]],
                }
                for r in range(n - 1, 0, -1):
                    choices = [
                        ((data + [0])[r : r + w], history[r + w]) for w in (1, 2)
                    ]
                    history[r] = [pay(i, choices) for i in range(len(states))]
                opts.append(history)
            # If one byte was already consumed, choose the length now.
            # Otherwise a common first record must work for both lengths.
            starts = [
                [max(u[r][i] for u in opts) for i in range(len(states))] for r in (1, 2)
            ]
            self.assertEqual(starts[0], b[p])
            first = [([0], starts[0]), ([0, 0], starts[1])]
            self.assertEqual([pay(i, first) for i in range(len(states))], a[p])
