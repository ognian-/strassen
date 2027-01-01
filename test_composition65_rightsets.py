"""Small independent checks on the physical locks, apertures and tariffs."""

import unittest
from collections import Counter
from itertools import combinations, pairwise

from composition.sixtyfive import rightsets_lock as game
from composition.sixtyfive.rightsets_phase import read


def bill(n):
    return read("rightsets_" + n, 65)


class TestObligations(unittest.TestCase):
    def test_strikes(self):
        v = bill("lock")
        lookup = {tuple(t): tuple(a) for t, a, q in v["terms"]}
        lifts = {tuple(a): tuple(q) for t, a, q in v["terms"]}
        self.assertEqual((len(lookup), len(lifts)), (109, 36))
        _, L = game.materials()
        self.assertEqual(len(L), 387)
        lists = set(map(tuple, L))
        for W in L:
            self.assertIn(tuple(sorted(lifts[lookup[t]] for t in W)), lists)
        for j, m, B, (digits, u, offset) in v["obstructions"]:
            for k in (1, 2, 7):
                lots = [q + (k if j == 1 or i else 0) for i, q in enumerate(m)]
                if any(not lots[i] for i in B):
                    continue
                n = sum(q - (d == 1) for q, d in zip(lots, digits, strict=True) if d)
                self.assertEqual(n, u * k + offset)
                self.assertLess(n, 2 * k)
                for target in game.bases(j):
                    if any(digits[x] == 2 for x in target):
                        continue
                    self.assertTrue(
                        any(
                            digits[x] == 1
                            and game.dual(j, tuple(B), x) != game.dual(j, target, x)
                            for x in target
                        )
                    )
        for t, full, late, locked, one in v["schedule"]:
            self.assertTrue(late <= one <= locked <= full)

    def test_slots(self):
        d = bill("slots")
        P = d["dates"]["paths"]
        flags = {e for _, _, _, e, w in P}
        self.assertEqual(flags, {0, 1})
        M = {m for i, j, m, e, w in P if i == 0}
        self.assertEqual(len(M), 81)
        for q in range(8):
            A = [28 + 3 * i - (i >= q) for i in range(7)]
            self.assertTrue(all(sum(m >> x & 1 for x in A) >= 2 for m in M))
        for veto, H, Y in d["dates"]["tests"]:
            self.assertFalse(set(H) & set(veto))
            if Y:
                V = [((7 << a) | (7 << b)) for a, b in Y]
                self.assertTrue(set(V) <= M)
                self.assertTrue(
                    all(
                        not (a & b) & ~sum(1 << d for d in veto)
                        for a, b in combinations(V, 2)
                    )
                )
            else:
                self.assertTrue(
                    any(
                        not set(veto) & {28 + 3 * i - (i >= q) for i in range(7)}
                        for q in range(8)
                    )
                )
        self.assertTrue(
            all(not unresolved for k, C, unresolved in d["prices"]["small"])
        )
        Q = read("rightsets_matrix", 60)["clients"]
        self.assertEqual(
            [(i, j, M) for i, j, M, _, t in d["prices"]["projected"] if t <= 2],
            [(0, 2, [1, 5]), (0, 6, [1, 2])],
        )
        # Every whole-type outside capacity is at most the mass on k=0.
        self.assertLess(Q["marginals"][2][0], 51768 - 18667 - 21004)

    def test_directions(self):
        from composition.sixtytwo.rightsets_outage import native, routed

        for (p, trials), V, U in zip(
            bill("total"),
            read("rightsets_outage", 62)["routes"],
            read("rightsets_programs", 61)["exchange"],
            strict=True,
        ):
            self.assertEqual(p, V["p"])
            J = U["permutation"]
            for row in trials:
                A = [
                    routed(V["routing"][i], J if i else range(len(J)))[0]
                    for i in row["routes"]
                ]
                P = set.intersection(*(set(native(R)) for R in A))
                deck = [dict(zip(t, s, strict=True)) for t, s in row["sensors"]]
                self.assertEqual(len({tuple(v.items()) for v in deck}), len(deck))
                tri = sum(len(d) == 3 for d in deck)
                ext = tri + sum(
                    (v[0], v[1], w[1]) not in P
                    for v, w in row["sensors"]
                    if len(v) == 2
                )
                self.assertEqual(row["price"], [len(deck), ext, tri])
                for R in A:
                    for c in list(zip(*R, strict=True))[1:-1]:
                        support = {j for j, v in enumerate(c) if v}
                        E = [
                            support.intersection(d)
                            for d in deck
                            if sum(v * c[j] for j, v in d.items()) % p == 0
                            and support.intersection(d)
                        ]
                        for k in range(len(E) + 1):
                            reach = {min(support)}
                            for _ in range(len(support)):
                                for j, e in enumerate(E):
                                    if j != k and reach & e:
                                        reach.update(e)
                            self.assertEqual(support, reach)

    def test_exits(self):
        A = bill("exits")
        B = read("rightsets_exit", 64)
        depths = Counter()
        for H, G in zip(A, B, strict=True):
            for j, q in enumerate(H):
                self.assertEqual(q["dropped"], j % 2 + G["rows"][j // 2]["changed"][3])
                Y = [t for t in q["proofs"] if not t[1]]
                self.assertEqual(q["consistent"], len(Y))
                self.assertEqual(len({t[0] for t in Y}), len(Y))
                self.assertTrue(
                    all(t[0].bit_count() + q["dropped"] == 81 and t[5] == 0 for t in Y)
                )
                self.assertEqual(q["failed"], len(Y))
                for t in Y:
                    depths[j % 2] += 1
        self.assertEqual(depths, {0: 218, 1: 5893})

    def test_controller(self):
        from composition.sixtyfive.rightsets_phase import invert, table

        v = bill("phase")
        self.assertGreater(v["mixed"], v["pure"])
        # Unordered home positions and both orientations, including the spare losses.
        for x, y in [(2, 8), (9, 9)]:
            for d in (0, 1):
                L = (
                    tuple(
                        tuple(v for v in reversed(range(13)) if v != i) for i in (x, y)
                    ),
                    x,
                    y,
                    d,
                )
                for F in combinations(range(28), 2):
                    T = table(L, F)
                    Y = list(invert(T, F))
                    self.assertIn(L, Y)
                    self.assertTrue(
                        len(Y) == 1 if F[0] < 14 <= F[1] else 1 <= len(Y) <= 2
                    )

    def test_fees(self):
        from composition.sixtyfive.rightsets_tickets import events

        self.assertEqual(min(t[0] for t in events(-1, 8, 3, 3)), 8)
        self.assertEqual(min(t[0] for t in events(-1, 9, 2, 3)), 7)
        data = bill("tickets")["rounds"]
        self.assertEqual(len(data["matchings"]), 15)
        self.assertEqual(
            sorted(tuple(e) for r in data["extension"] for e in r),
            list(combinations(range(18), 2)),
        )
        self.assertEqual(data["hidden"], read("rightsets_joint", 64)["hidden"])
        for d, c, q, C in data["rounds"]:
            for h, z, g, t, labels, v in C:
                self.assertEqual(bool(g), d in (4, 6))
                self.assertLessEqual(g, t)
                self.assertLessEqual(t, q)
                self.assertEqual(sum(m for price, m in labels), g)

    def test_binary(self):
        F = bill("cycles")
        D = {(i, j): (flags[0], iter(Q)) for i, j, flags, Q in F["plans"]}
        self.assertEqual(len(D), 55)
        T = read("rightsets_receipt", 62)["cuts"]["records"]
        for i, j, H, _ in T:
            t, U = D[tuple(sorted([i, j]))]
            for z in range(32):
                L = [q for q, w in enumerate(H, 6) if (w ^ z).bit_count() <= 1]
                if not L:
                    continue
                r, c = next(U)
                self.assertEqual(z, r)
                for h in range(16):
                    if (h ^ c).bit_count() <= 1:
                        self.assertNotIn(F["tables"][t][h], [i, j, *L[:-1]])
        self.assertEqual([r[3] for r in F["small"]], [4, 4])
        self.assertEqual([r[3] for r in F["separate"]], [8, 5])

    def test_cold(self):
        D = bill("cold")
        self.assertEqual(D["named"], 72)
        Q = D["reopened"]
        self.assertEqual((Q["peak"], Q["price"]), (16, 5))
        self.assertIn([264, 0], [r[:2] for r in Q["answers"]])
        self.assertEqual(1023, sum(n for label, n in Q["failed"]) + len(Q["answers"]))

    def test_distinct_rounds(self):
        data = bill("tickets")["rounds"]
        G = read("rightsets_clients", 61)["clients"]
        M = [sum(1 << G.index(e) for e in r) for r in data["matchings"]]
        for h, z, Q in read("rightsets_quotas", 62)["clients"]["competitors"]:
            count = 0
            for W in combinations(range(15), 4):
                a, b, c, d = (M[x] for x in W)
                projected = min(((a | b | c | d) & q).bit_count() for q in Q)
                physical = min(sum((M[x] & q).bit_count() for x in W) for q in Q)
                count += projected < physical
                if W == (0, 1, 7, 10):
                    self.assertEqual((projected, physical), (1, 2))
            self.assertEqual(count, 157 if h >= 2 and z == "now" else 130)

    def test_causal(self):
        from itertools import product

        from composition.sixtyfive.rightsets_tickets import events

        Q = [1, 2, 3, 6]
        for f, e in product((8, 9), (-1, 1)):
            for a, b in product(Q, repeat=2):
                v = -7 if (f, e) == (9, 1) else e
                waive = e == -1 and a == 3
                costs = [
                    g for g, u, c, t in events(v, f, a, b) if bool(c == 1) == waive
                ]
                self.assertEqual(min(costs) > 7, e == -1 and a == b == 3)

    def test_completed_populations(self):
        from itertools import product

        X = read("rightsets_matrix", 60)["clients"]
        controls = read("rightsets_reserve", 63)["matrix"]["controls"]
        self.assertEqual(controls, [[0, 0], [7737, 1]])
        tuples = list(product(range(4), range(2), range(2), range(2)))

        def marginals(Q):
            return [
                [
                    sum(q for x, q in Q.items() if tuples[x][j] == v)
                    for v in range(len(h))
                ]
                for j, h in enumerate(X["marginals"])
            ]

        def fill(i, j, R, directions):
            mask = X["masks"][i] | X["masks"][j]
            Q = Counter(R)
            for x in range(32):
                if mask >> x & 1:
                    Q[x] += 8
            used = marginals(Q)
            # Couple each coordinate by aligned intervals with the trigger first.
            L = []
            ends = {0}
            for h, A in enumerate(directions):
                p = 0
                B = []
                for v in A:
                    p += X["marginals"][h][v] - used[h][v]
                    ends.add(p)
                    B.append((p, v))
                L.append(B)
            Z = sorted(ends)
            for a, b in pairwise(Z):
                x = tuples.index(tuple(next(v for t, v in B if t >= b) for B in L))
                self.assertTrue(mask >> x & 1)
                Q[x] += b - a
            self.assertEqual(marginals(Q), X["marginals"])
            self.assertTrue(all(Q[x] >= q for x, q in R.items()))
            self.assertTrue(all(t >= 0 for t in Q.values()))
            return {x: n for x, n in Q.items() if not mask >> x & 1}

        physical = {2: 1, 18: 1, 5: 3, 14: 3}
        self.assertEqual(
            fill(3, 4, physical, ((0, 1, 2, 3), (1, 0), (1, 0), (0, 1))), {2: 1, 18: 1}
        )
        projected = {x: 1 for x in (1, 2, 4, 5, 6, 8, 12, 13, 15)}
        projected[2] = 6500
        self.assertEqual(
            fill(0, 6, projected, ((1, 0, 2, 3), (0, 1), (1, 0), (0, 1))),
            {1: 1, 2: 6500},
        )

    def test_return_cost(self):
        schedules = [tuple(28 + 3 * i - (i >= u) for i in range(7)) for u in range(8)]

        def moved(x, y):
            return sum(a != b for a, b in zip(x, y, strict=True))

        fees = []
        for initial in schedules:
            fees.append(
                max(
                    min(
                        moved(initial, service)
                        for service in schedules
                        if veto not in service
                    )
                    for veto in range(1, 54)
                )
            )
        self.assertEqual(fees, [7, 6, 5, 4, 4, 5, 6, 7])
        self.assertEqual([s for s in schedules if 28 not in s], [schedules[0]])
        self.assertEqual([s for s in schedules if 45 not in s], [schedules[-1]])

    def test_deep_controls(self):
        D = bill("further")
        self.assertEqual([r[0] for r in D], [[3407, t] for t in (3621, 3753, 3565)])
        self.assertEqual([r[1:] for r in D], [[123, 124, 0, 37, []]] * 3)
        E = bill("exits")
        self.assertEqual([g["proofs"][0][5] for g in E[1][0:6:2]], [-1] * 3)
        self.assertEqual([g["proofs"][0][5] for g in E[0][0:6:2]], [0] * 3)
