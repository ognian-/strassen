"""Independent checks for the LXII physical service transfers."""

import unittest
from itertools import combinations

from composition.fiftyseven.rightsets import read
from composition.sixtyone.rightsets_allowance import Q
from composition.sixtytwo import rightsets_delay as delay
from composition.sixtytwo import rightsets_outage as points
from composition.sixtytwo import rightsets_quotas as quotas


def get(key):
    return read("rightsets_" + key, 62)


class Rightsets(unittest.TestCase):
    def test_rank(self):
        z = get("rank")
        self.assertEqual(
            (len(z["cases"]), len(z["spaces"]), z["all"], z["new"]), (26, 20, 387, [])
        )
        self.assertEqual(sum(r["labels"] for r in z["cases"]), 641477)
        self.assertEqual(
            [j for j, r in enumerate(z["cases"]) if r["widths"]],
            [0, 1, 6, 7, 20, 24, 25],
        )
        self.assertEqual(z["repetitions"], {"different_rulings": 36})
        self.assertEqual(z["retained"], [[3, 8], [4, 57], [5, 138], [6, 136], [7, 48]])
        self.assertTrue(all(r["lifts"] == r["old"] for r in z["cases"]))

    def test_delivery(self):
        d = get("delay")["exposure"]
        for k, r in enumerate(d["panels"]):
            q = r["disjoint"]
            self.assertEqual(len(q), 4 + k)
            self.assertTrue(all(j - i >= 8 - k for i, j in combinations(q, 2)))
            self.assertEqual(r["count"], (5, 147, 624)[k])
            self.assertEqual(len(r["first"]), len(q))
            for s in (r["first"], r["last"]):
                self.assertTrue(
                    all(any(k <= t - h <= 7 for t in s) for h in d["starts"])
                )

    def test_bank(self):
        z = get("delay")["fold"]
        self.assertEqual(z["table"][-1], [[4, 5], 3432])
        self.assertEqual(sum(k for _, k in z["table"]), 19656)
        self.assertEqual(z["triangles"], [[3, 650], [4, 650]])
        self.assertEqual([sum(S) for S in z["cycles"]], [2 * i for i in range(1, 27)])
        self.assertEqual(sum(delay.close([{1, 2}, {2, 3}, {2, 4}, {2, 3}, {1, 2}])), 4)

    def test_clients(self):
        R = get("quotas")["clients"]
        for m in ["now", "later"]:
            for k in (1, 2, 3):
                for d, n in R["regular"]:
                    U = [r for r in R["prices"] if r[:3] == [d, k, m]]
                    self.assertEqual(sum(r[5] for r in U), n)
                    self.assertEqual(
                        {r[3] for r in U},
                        set(range(max(0, d - 15), min(2, d // 2) + 1)),
                    )
                    self.assertTrue(all(r[3] == r[4] for r in U))
        self.assertEqual(R["controls"], [1, 4, 8, 16])
        self.assertEqual(R["regular"][-2], [16, 76])

    def test_perturbations(self):
        z = get("quotas")["board"]
        c = read("rightsets_matrix", 60)["clients"]
        self.assertEqual([L[0][3] for L in z["control"]], [0, 7737])

        def totals(V):
            return [
                [sum(n for t, n in V if Q[t][j] == k) for k, _ in enumerate(v)]
                for j, v in enumerate(c["marginals"])
            ]

        for i, j, h, W, changes in z["bank"]:
            self.assertGreaterEqual(h, 192)
            U = c["masks"][i] | c["masks"][j]
            self.assertEqual(sum(1 << t for t, v in W), U)
            self.assertEqual(totals(W), c["marginals"])
            self.assertEqual(
                set(quotas.indices(quotas.FULL ^ U)), {t for t, _ in changes}
            )
            for t, V in changes:
                self.assertEqual(totals([(t, 1)]), totals(V))
                self.assertTrue(all(v > 192 * max(1, dict(V).get(s, 0)) for s, v in W))

    def test_hidden_route(self):
        a = get("outage")
        for row in a["routes"]:
            p = row["p"]
            u, v = row["paths"]

            def pair(s, row=row, p=p):
                return sum(x * y for x, y in zip(s, row["collision"], strict=True)) % p

            self.assertEqual((pair(u), pair(v)), (0, p - 2))
            self.assertTrue(row["shared"])
            self.assertEqual(row["prices"][2][2:4], [28, 21] if p == 383 else [31, 23])
            for i, path in enumerate(row["routing"]):
                t = next(
                    r["permutation"]
                    for r in read("rightsets_programs", 61)["exchange"]
                    if r["p"] == p
                )
                R, _ = points.routed(path, t if i else range(len(t)))
                for c in list(zip(*R, strict=True))[1:-1]:
                    seen = {next(j for j, v in enumerate(c) if v)}
                    for _ in c:
                        for x, y, d in row["prices"][2][4]:
                            if (
                                (x in seen or y in seen)
                                and c[x]
                                and c[x] + d * c[y] == 0
                            ):
                                seen.update([x, y])
                    self.assertEqual(len(seen), sum(map(abs, c)))

    def test_helpers(self):
        a = get("outage")
        self.assertEqual(a["weak"], [0, 43])
        self.assertEqual([len(x[3]) for x in a["windows"]], [49, 46, 36, 44])
        for idx, (i, S, tree, stock, hist) in enumerate(a["windows"]):

            def visit(V, used, S=S, idx=idx):
                if isinstance(V, int):
                    return
                base, p, q, left, right = V
                self.assertIn(base, S)
                for z in p, q:
                    self.assertLessEqual(len(z), 3 + (not idx))
                    self.assertIn(points.Lvalue(z) ^ points.T[base], (0, 65535))
                W = [points.P[j] for j in [base, *p, *q]]
                self.assertTrue(used.isdisjoint(W))
                self.assertEqual(len(set(W)), len(W))
                for u in left, right:
                    visit(u, used | set(W))

            for t in tree:
                visit(t, {points.P[i]})
            self.assertEqual(sum(n for _, n in hist), 16 * 119 * 2)

    def test_moves(self):
        z = get("receipt")
        self.assertEqual(
            z["cuts"]["counts"], [[[2, 2], 44], [[3, 2], 54], [[4, 2], 10], [[5, 2], 2]]
        )
        for i, j, A, (_, q, m, (P, policy)) in z["cuts"]["records"]:
            L = [
                [d for d, v in enumerate(A, 6) if (r ^ v).bit_count() <= 1]
                for r in range(32)
            ]
            calls = [set(v[:-1]) for v in L if v]
            self.assertTrue(
                all(h in P and h not in v for v, h in zip(calls, policy, strict=True))
            )
            self.assertEqual(set.union(*calls), set(range(6, 17)) - {i, j})
        for row in z["prices"]:
            for case in row["results"]:
                self.assertEqual(
                    case["front"][0][1],
                    [1, 6, 8]
                    if row["changing"] and row["name"] == "burst"
                    else [0] * 3,
                )

    def test_mobile(self):
        D = get("mobile")
        self.assertEqual([len(x["sets"]) - 1 for x in D], [10, 2, 43])
        for r, k in zip(D, (81, 162, 486), strict=True):
            self.assertEqual(
                [x for x in r["results"] if x[0][0] == "full"],
                [[["full", 129, True], k]],
            )
            self.assertEqual(
                sum(a for (s, _, _), a in r["results"] if s == "small"), 81
            )
            self.assertTrue(all(b == 129 for i, c, b in r["controls"]))
        self.assertEqual(
            [r["offers"][j] for r in D for i, j, *_ in r["unresolved"]],
            [[3407, 35]] * 2,
        )

    def test_dates(self):
        W = get("announced")["rows"]
        self.assertEqual(len(W), 496)
        V = {(i, j): (n, x) for i, j, h, w, q, n, s, x in W if q >= 0}
        self.assertEqual(len(V), 459)
        self.assertEqual(V[0, 7], (15, []))
        self.assertEqual(V[0, 8], (17, [12]))
        self.assertEqual(V[1, 8], (21, list(range(8, 20))))
        self.assertNotIn((20, 23), V)
        for i, j, h, w, q, n, s, x in W:
            if q >= 0:
                self.assertEqual(n, 2 * (j - i + q) - 1)
                self.assertTrue(all(0 < t < n for t in x))

    def test_detour_control(self):
        from composition.fiftysix.toruslocks import Board, switch

        b = Board()
        x, y = b.order[20], b.order[23]
        goal = tuple({x: y, y: x}.get(v, v) for v in b.order)
        background = tuple(v for v in b.order if v not in (x, y))
        good = []

        def walk(p, I, d):
            if p == goal:
                good.append((len(I), I))
                return
            if len(I) == 7:
                return
            for j in range(19, 24):
                k = d + (goal.index(p[j]) < goal.index(p[j + 1]))
                if k <= 1 and b.cross(p, j)[0] <= 40:
                    z = switch(p, j)
                    walk(
                        z, [*I, tuple(v for v in z if v not in (x, y)) != background], k
                    )

        walk(b.order, [], 0)
        self.assertEqual({d for d, I in good}, {7})
        self.assertEqual(
            [i for i in range(1, 8) if all(I[i - 1] for d, I in good)], [4, 5, 6]
        )

    def test_fourth_address(self):
        D = get("bins")
        self.assertEqual(
            [t[:2] for t in D["controls"]],
            [
                [128, 18],
                [768, 4],
                [768, 4],
                [129, 999],
                [6, 13],
                [768, 4],
                [768, 4],
                [129, 999],
                [40, 999],
                [556, 999],
                [40, 999],
            ],
        )
        self.assertEqual(D["controls"][0][-1], [[24, 0], [66, 6], [57, 128], [15, 0]])
        self.assertEqual(D["controls"][4][-1], [[24, 0], [66, 6], [57, 6], [15, 0]])
        self.assertEqual(sum(m for g, m in D["profiles"]), 320)
        self.assertEqual(len(D["feasible"]), 72)
        self.assertEqual(
            sum(m for (w, p, v), m in D["profiles"] if v < 999 and w[0] == 516), 40
        )
        A = read("rightsets_marks", 61)["all_named"]
        self.assertEqual(len(A), 320)
        for j, bill, v in D["feasible"]:
            z, k, _, _ = A[j - 11][0]
            self.assertIn(z[:4], ([516, 129, 40, 768], [768, 129, 516, 40]))
            self.assertEqual(v[1], [81, z[3]])
            self.assertLessEqual(len({t for n, t in v if t}), 2)
            if bill == 4:
                self.assertEqual(k, [1, 0, 0, 0, 1])
        for y in (596, 636):
            for paid in (0, 1):
                V = [
                    A[j - 11][0]
                    for j, b, v in D["feasible"]
                    if b == 4 and A[j - 11][0][0][-1] == y
                ]
                self.assertIn([0, paid], [s[-1] for s in V])
