"""Reparse the commanded move, installed bases, seats, and physical electrodes."""

from itertools import combinations
from unittest import TestCase

from composition.sixty.rightsets_matrix import Board
from composition.sixtyfour.rightsets_return import emit_table, options, tariffs
from composition.sixtyfour.rightsets_steer import masks
from composition.sixtythree.rightsets_two import lx


class Physical(TestCase):
    def test_return(self):
        for x, y in [(9, 2), (4, 13), (6, 3)]:
            for d in [0, 1]:
                W = tuple(j for j in range(14) if j not in (x, y))
                table = ((W, W[2:] + W[:2]), x, y, d)
                path = (
                    (1, 2),
                    (1, 20),
                    (1, 3),
                    (1, 2),
                    (2, 20),
                    (19, 20),
                    (1, 20),
                    (1, 2),
                )
                states = {}
                for k, L in enumerate(path):
                    A = emit_table(table, L)
                    self.assertEqual(states.setdefault(L, A), A)
                    choices = list(options(A, L))
                    self.assertIn(table, choices)
                    self.assertLessEqual(len(choices), 2)
                    if k:
                        a, b = tariffs(states[path[k - 1]], A)
                        self.assertLessEqual(a, 4)
                        self.assertLessEqual(b, 5)

    def test_product_stock(self):
        D = lx.read("rightsets_all", 64)
        self.assertEqual(
            (D["test"]["labels"], len(D["test"]["lists"]), D["total"]),
            (1058154, 43, 387),
        )
        L = [lx.decode(v[1:]) for v in lx.read("sevenlabels")["packed"]]
        L += [lx.decode(v[3]) for v in lx.read("rightsets_rank", 58)["flips"]]
        T = lx.tensor(L[0])
        for W in L:
            self.assertEqual(lx.tensor(W), T)
            self.assertEqual([x for x in W if x[0] == 195], [lx.FIX])
            self.assertEqual(len(lx.span(lx.outer(x, y) for x, y, z in W)), 15)
        S = lx.read("rightsets_basis", 64)
        colors = {tuple(x): j for j, T in enumerate(S["coloring"]) for x in T}
        self.assertEqual(len(colors), 109)
        for W in L:
            self.assertEqual({colors[t] for t in W}, set(range(15)))
        self.assertEqual(len(S["prices"]), 511)
        self.assertEqual(min(k for k, u in S["prices"]), len(S["deck"]))
        for i, j in enumerate(S["placements"]):
            available = set(map(tuple, S["deck"][:i] + S["deck"][i + 1 :]))
            self.assertTrue(all((y, z) in available for x, y, z in L[j]))

    def test_punctures(self):
        A = lx.read("rightsets_steer", 64)["commands"]
        V = masks()
        self.assertEqual(len(A["all"]), 37)
        for Q in combinations(range(6, 17), 3):
            self.assertTrue(any(ok and S.issuperset(Q) for i, j, r, ok, S in V))
        for dual, erased, n, W, _ in A["codes"]:
            self.assertEqual(n, (3 if erased else 5) + dual)
            self.assertEqual(len(W), 4 << dual)
            for x, y in combinations(W, 2):
                self.assertGreaterEqual((x ^ y).bit_count(), 3 - erased)
        for S in A["all"]:
            self.assertTrue(all(set(S) - R for i, j, r, ok, R in V))

    def test_marginal(self):
        C = lx.read("rightsets_matrix", 60)["clients"]
        D = lx.read("rightsets_joint", 64)
        for w, _, Z in D["board"]["examples"]:
            if not w:
                continue
            entries, cost = Z
            self.assertEqual(sum(m for t, m in entries), 2338)
            self.assertEqual([cost[4], cost[3]], [0, 1])
            self.assertLessEqual(sum(m for t, m in entries if t & 5 == 4), w)
        self.assertEqual(C["marginals"][3][0] - C["marginals"][0][1], 2337)
        for h, t, cases in D["fees"]:
            for pos, d, n, g, Q, F in cases:
                if not g:
                    continue
                a, b, E, proj, counts = F
                self.assertLess(a, b)
                self.assertEqual((min(proj), min(counts)), (a, b))
                self.assertEqual(len(E), 3 * d)
                V = sorted({x for p in E for x in p})
                self.assertEqual(len(V), 6)
                self.assertTrue(all(sum(i in p for p in E) == d for i in V))
                if pos:
                    self.assertEqual(len(set(map(tuple, E))), 15)

    def test_dirty(self):
        B = Board()
        X = lx.read("rightsets_slack", 64)
        self.assertEqual(len(X), 10)
        for R in X:
            i, j = R["pair"]
            if not R["kept"]:
                continue
            shared = R["shared"]
            if R["cover"]:
                self.assertTrue(
                    all(any(v >> t & 1 for t in R["cover"]) for v in R["masks"])
                )
            for mask, ext, *W in R["sample"]:
                self.assertEqual(int(any(k < i or k >= j for k in W)), ext)
                P = list(B.order)
                self.assertEqual(len(W), R["length"])
                left = [x for k, x in enumerate(P) if k not in (i, j)]
                v = 0
                for d, k in enumerate(W, 1):
                    self.assertLessEqual(B.cross(P, k)[0], R["fee"])
                    P[k], P[k + 1] = P[k + 1], P[k]
                    if [x for x in P if x in left] != left:
                        v |= 1 << d
                self.assertEqual(mask, v)
                self.assertEqual(v & shared, shared)
                P[i], P[j] = P[j], P[i]
                self.assertEqual(tuple(P), B.order)

    def test_surviving(self):
        Q = lx.read("rightsets_ternary", 64)
        for p, cases in Q:
            for s in cases:
                menu = [[(x, 1), (y, h)] for x, y, h in s["pairs"][2]]
                menu += [
                    list(zip(t, [1, h, k], strict=True)) for _, t, h, k in s["triples"]
                ]
                self.assertEqual(len({tuple(z) for z in menu}), len(menu))
                for x, y, d in s["mandatory"]:
                    self.assertGreaterEqual(
                        sum(dict(U).get(x, 0) * dict(U).get(y, 0) == d for U in menu), 2
                    )

    def test_exit(self):
        Q = lx.read("rightsets_exit", 64)
        self.assertEqual(len(Q), 3)
        for row in Q:
            self.assertEqual(len(row["rows"]), 6)
            for h in row["rows"]:
                V = row["cert"][h["first"] : h["stop"]]
                self.assertEqual(sum(z for w, z, *_ in V), h["count"])
                for v, chosen, c, n, fail, U, trail in V:
                    self.assertEqual(c + len(U), n)
                    self.assertEqual(fail, n > 128 or bool(trail and trail[-1] == -1))
                    if chosen:
                        self.assertEqual(81 - v.bit_count(), h["changed"][3])

    def test_withdrawal(self):
        Q = lx.read("rightsets_menu", 64)
        self.assertEqual(len([v for i, v in Q["policy"] if i >= 11]), 72)
        self.assertEqual(len(Q["swaps"]), 20)
        self.assertEqual([n for n, menus in Q["menus"] if menus], [10])
        self.assertEqual(
            {q for i, r in Q["policy"] for q in range(5) if r >> q & 1}, set(range(5))
        )
        for i, U in Q["tests"]:
            self.assertTrue(U["substitution"])
            self.assertIn(U["service"][1], [t for t, k in U["substitution"]])

    def test_sensor_connectivity(self):
        from composition.sixtytwo.rightsets_outage import routed

        costs = lx.read("rightsets_ternary", 64)
        original = lx.read("rightsets_outage", 62)["routes"]
        for (p, trials), V, U in zip(
            costs, original, lx.read("rightsets_programs", 61)["exchange"], strict=True
        ):
            self.assertEqual(p, V["p"])
            J = U["permutation"]
            for row in trials:
                deck = [{x: 1, y: d} for x, y, d in row["pairs"][2]]
                deck += [
                    dict(zip(t, (1, h, k), strict=True))
                    for z, t, h, k in row["triples"]
                ]
                self.assertLessEqual(row["pairs"][:2], row["first"][:2])
                for i in row["order"]:
                    A, _ = routed(V["routing"][i], J if i else range(len(J)))
                    for c in list(zip(*A, strict=True))[1:-1]:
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

    def test_degree_bound(self):
        old = lx.read("rightsets_clients", 61)["clients"]
        rivals = lx.read("rightsets_quotas", 62)["clients"]["competitors"]
        teams = sorted(u for (u,) in (p for p in old if len(p) == 1))
        edges = list(combinations(teams, 2))
        costs = {
            tuple(
                sum(
                    1 << j for j, e in enumerate(edges) if r >> (old.index(list(e))) & 1
                )
                for r in R
            )
            for h, z, R in rivals
        }
        left = dict.fromkeys(teams, 3)

        def search(n=0, X=0, Y=0, start=0):
            if n == 8:
                for U in costs:
                    a = min((X & u).bit_count() for u in U)
                    b = min((X & u).bit_count() + (Y & u).bit_count() for u in U)
                    self.assertEqual(a, b)
                return
            for j in range(start, len(edges)):
                a, b = edges[j]
                if left[a] and left[b]:
                    left[a] -= 1
                    left[b] -= 1
                    search(n + 1, X | 1 << j, Y | (X & 1 << j), j + (X >> j & 1))
                    left[a] += 1
                    left[b] += 1

        search()
        Q = lx.read("rightsets_joint", 64)
        for h, z, rows in Q["fees"]:
            self.assertEqual([d for b, d, n, f, *_ in rows if f], [4, 6])
        for n, u, g, _, domains, early in Q["hidden"][0]:
            self.assertTrue(all(domains))
            self.assertEqual(early, [3] if u == 1011 else [])

    def test_waiver(self):
        for v in lx.read("rightsets_steer", 64)["grants"]:
            fees = v["blind"]
            sharp = 72 if v["variable"] else 0
            self.assertEqual(sum(m for (h, d, k), m in fees if k > 7), sharp)
            self.assertEqual(sum(m for (h, d), m in v["cover"] if not d), sharp)
            self.assertTrue(
                all((h, d, k) == (3, 3, 8) for (h, d, k), m in fees if k > 7)
            )

    def test_inventory_retraction(self):
        D = lx.read("rightsets_basis", 64)
        C = [[tuple(v) for v in group] for group in D["components"]]
        base = [lx.FIX[1:], *(C[i][0] for i in [3, 4, 13, 11, 18, 25, 27])]
        tri = C[0][:3]
        other = C[1]
        plane = [C[2][j] for j in (0, 2, 3, 7, 6)]
        image = {x: x for x in [*base, *tri, *other, *plane]}
        for v in C[0][1:]:
            image[v] = tri[1 + (v[0] & 1)]
        for a, L in enumerate(((0, 1, 5), (2,), (3, 4), (7, 9), (6, 8, 10))):
            for j in L:
                image[C[2][j]] = plane[a]
        for j in (7, 28):
            image[C[j][0]] = plane[0]
        for S in [
            (3,),
            (4, 5, 6, 8, 29),
            (13, 14),
            (11, 24, 23, 9, 10),
            (18, 15, 16, 12),
            (25, 17, 20, 19),
            (27, 26, 21, 22),
        ]:
            for j in S:
                image[C[j][0]] = C[S[0]][0]
        self.assertEqual(len(image), 51)
        self.assertTrue(all(image[x] == x for x in image.values()))
        L = [lx.decode(v[1:]) for v in lx.read("sevenlabels")["packed"]]
        L += [lx.decode(v[3]) for v in lx.read("rightsets_rank", 58)["flips"]]
        family = {frozenset((y, z) for x, y, z in W) for W in L}
        core = {
            frozenset([*base, *g, *h, *(plane[i] for i in t)])
            for g in combinations(tri, 2)
            for h in combinations(other, 2)
            for t in combinations(range(5), 3)
            if t not in ((0, 1, 2), (0, 3, 4))
        }
        self.assertEqual(len(core), 72)
        self.assertTrue(core <= family)
        self.assertEqual({frozenset(image[d] for d in W) for W in family}, core)

    def test_graph(self):
        D = lx.read("rightsets_slack", 64)[2]
        self.assertEqual(D["pair"], [0, 25])
        A = [x for x, v, *W in D["sample"]]
        self.assertEqual((len(A), len(D["masks"])), (81, 44527))
        self.assertTrue(all(any(x & y == x for x in A) for y in D["masks"]))
        E = {(i, j) for i in [0, 1] for j in [3, 4, 5, 6]} | {(2, 5), (2, 6), (3, 6)}
        self.assertEqual(
            {tuple(j for j in range(7) if v >> (28 + 3 * j) & 1) for v in A}, E
        )
        for i, j in E:
            self.assertIn((7 << (26 + 3 * i)) | (7 << (26 + 3 * j)), A)
        for k, probe, evade, num in [
            (1, range(7), [4, 4, 25, 25, 13, 16, 36], 2),
            (2, [1, 2, 12, 34, 46, 56, 35], [4, 4, 25, 25, 13, 16, 36], 4),
            (3, [456, 356, 345, 16, 12], [4, 25, 13, 16, 36], 4),
        ]:

            def digits(v, k=k):
                return set(map(int, str(v).zfill(k)))

            for e in E:
                self.assertGreaterEqual(
                    sum(bool(digits(s) & set(e)) for s in probe), num
                )
            F = [tuple(map(int, str(v).zfill(2))) for v in evade]
            self.assertTrue(set(F) <= E)
            for W in combinations(range(7), k):
                self.assertLessEqual(sum(bool(set(W) & set(t)) for t in F), num)
