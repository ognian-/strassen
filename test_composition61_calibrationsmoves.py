"""LXI. Check physical options and extra constraints independently of the search."""

from fractions import Fraction
from itertools import combinations, permutations
from unittest import TestCase

from composition.sixty.calibrationsjets import bits, project
from composition.sixty.calibrationskits import names, signature
from composition.sixtyone.calibrations import old


class Moves(TestCase):
    def test_complements(self):
        bank = old(57, "wirecycle")
        G = [
            [
                (m, m ^ (1 << j), 0, 1, r)
                for m, d, r, _ in bank["records"]
                if d == 6
                for j in range(14, 39)
                if m >> j & 1
            ]
        ]
        G += [r["portfolio"] for r in old(57, "wirebills") if r["portfolio"]]
        limited = [[u for u in g if u[2] == 0] for g in G]
        cheap = []
        for g in limited:
            best = min(z[3:] for z in g)
            cheap.append([u for u in g if u[3:] == best])
        physical = (("direct", 4, G), ("single", 3, limited), ("best", 2, cheap))
        pairs = old(61, "calibrationsjets")["pairs"]
        for name, n, L in physical:
            count = won = 0
            replayed = {}
            for prefix, declared, V in pairs[name]["masks"]:
                self.assertEqual(declared.bit_count(), 2)
                self.assertTrue(all(b == c and bool(c) == bool(d) for a, b, c, d in V))
                count += bool(V[-1][0])
                # Every positive case, one independent family and all masks of it.
                key = tuple(prefix)
                if replayed and not V[-1][2] and key not in replayed:
                    continue
                if key not in replayed:
                    replayed[key] = project(prefix, L)
                valid = set(range(1 << n))
                for active, legal in replayed[key]:
                    mask = declared & active
                    for G in legal:
                        H = {v & mask for v in bits(G)}
                        valid = {v for v in valid if {v & mask, ~v & mask} <= H}
                self.assertEqual(valid, set(bits(V[-1][2])))
                if valid:
                    won += 1
                    self.assertEqual(
                        (name, declared, valid, V[-1][3]),
                        ("single", 3, {1, 2, 5, 6}, 255),
                    )
            self.assertEqual(
                (count, won),
                {"single": (172, 14), "direct": (306, 0), "best": (16, 0)}[name],
            )

    def test_last_move(self):
        D = old(61, "calibrationsjets")["banks"]
        M = old(58, "calibrations_decoder")["survey"]["overlap"]

        def score(P):
            return sum(M[i][x] for i, x in enumerate(P))

        V = sorted(((score(p), p) for p in permutations(range(7))), reverse=True)
        allow = [
            [sum(1 << i for i, (_, p) in enumerate(V) if p[h] != x) for x in range(7)]
            for h in range(7)
        ]
        for k, U, W in D["adaptive"]:
            for chronic, (value, (start, replies)) in enumerate((W, U)):
                t, P = start
                self.assertEqual(t, score(P))
                self.assertGreaterEqual(t, value)
                self.assertEqual(
                    {m for m, *_ in replies},
                    {j for j in range(128) if j.bit_count() == k},
                )
                for m, (q, Q), last in replies:
                    self.assertEqual(q, score(Q))
                    self.assertGreaterEqual(min(q, last), value)
                    open_set = (1 << len(V)) - 1
                    for j in bits(m):
                        self.assertNotEqual(Q[j], P[j])
                        if chronic:
                            open_set &= allow[j][P[j]]
                    prices = []
                    for F in combinations(range(7), k):
                        a = open_set
                        for j in F:
                            a &= allow[j][Q[j]]
                        self.assertTrue(a)
                        prices.append(V[(a & -a).bit_length() - 1][0])
                    self.assertEqual(min(prices), last)
        for key, z in [("three", 3), ("refresh_three_first", 2)]:
            v, rows = D[key]
            self.assertEqual(min(score(p) for _, p in rows), v)
            self.assertTrue(
                all(len(set(C)) >= z for C in zip(*(p for _, p in rows), strict=True))
            )
        self.assertEqual([u[0] for k, u, w in D["adaptive"]], [272, 174] + 5 * [141])
        self.assertEqual(
            [w[0] for k, u, w in D["adaptive"]], [279, 272, 220] + 4 * [204]
        )

    def test_two_alternatives(self):
        for base, prior, A, reports in zip(
            old(58, "calibrations_spares"),
            old(59, "cohort")["spares"],
            old(60, "calibrationsrights"),
            old(61, "calibrationsrights"),
            strict=True,
        ):
            oldset = {
                (tuple(p), j)
                for (_, W, _), R in zip(base["leaves"], prior["rows"], strict=True)
                for p in W
                for j in R[0]
            }
            self.assertEqual(len(oldset), 90)
            pots, single, actions = signature(A["start"])
            for r, receipt in enumerate(reports, 1):
                self.assertEqual(len(receipt["forced"]), 8)
                self.assertEqual(receipt["lower"], 84 if r == 1 else 132)
                self.assertEqual(receipt["unmatched"], [])
                [(absent, (kit, rows))] = receipt["matched"]
                self.assertEqual(
                    {(tuple(p), j) for p, j in absent},
                    {z for z in oldset if z[1] in (6, 11, 17)},
                )
                for labels, layout, num in [
                    ([l for l, _ in A["use"]], A["receipt"], 2),
                    (kit, rows, 47),
                ]:
                    self.assertTrue(set(labels) <= set(pots) and len(set(labels)) == 5)
                    self.assertEqual(
                        sorted(tuple(x) for _, W, _ in layout for x in W),
                        list(combinations(range(11), 2)),
                    )
                    rights = set()
                    cost = []
                    for group, (T, W, I) in zip(actions, layout, strict=True):
                        self.assertTrue(all(set(p) <= set(T) for p in W))
                        (mask,) = [m for t, _, m in group if list(t) == T]
                        M = mask if len(W) > 1 else single[tuple(W[0])]
                        self.assertEqual(set(I), set(names(M)) & set(labels))
                        cost.append(
                            1 + (8 if len(W) > 1 else 7) * ((len(I) + r - 1) // r)
                        )
                        rights.update((tuple(p), j) for p in W for j in I)
                    self.assertEqual(len(oldset - rights), num)
                    self.assertEqual(max(cost), 22 if r == 1 else 15)

    def test_job_clock(self):
        d = old(61, "calibrationsclock")
        n = d["size"]
        I = d["early"]
        self.assertEqual(
            [
                sum(min(I) >= q for q in range(n + 1)),
                sum(max(I) < q for q in range(n + 1)),
            ],
            [2, 62],
        )
        self.assertEqual(
            [x[0] for x in d["schedule"]], [max(63, 126 - t) for t in range(n + 1)]
        )
        for p in old(60, "calibrationsclock")["panels"]:
            prices = d["prices"][str(p["cap"])]
            for k, v in d["cuts"].items():
                a = Fraction(v)
                self.assertEqual(
                    list(map(Fraction, prices[k])),
                    [
                        (a * x + (135 - a) * y) / 135
                        for x, y in zip(
                            p["duration"][0], p["duration"][-1], strict=True
                        )
                    ],
                )

    def test_population(self):
        D = old(61, "calibrationsphase")
        P = old(60, "calibrationsphase")["cases"]
        counts = {}
        for c in P:
            if c["kind"] == "stable":
                continue
            R = D["receipts"][str(c["ids"][0])]
            _x, y, z, _, T = c["total"]

            def mismatch(h, T=T, y=y):
                a = min((h - 1) * u + v for u, v in T)
                return all(v != y or (h - 1) * u + v != a for u, v in T)

            h = next((k for k in range(1, 63) if mismatch(k)), None)
            self.assertEqual(h, R["total_first"])
            counts[h] = counts.get(h, 0) + 1
            self.assertEqual(bool(h), bool(z))
            self.assertEqual(len(R["books"]), 39)
            for L in R["claims"].values():
                self.assertNotIn("inside", L)
                self.assertNotIn("higher", L)
                if "split" in L:
                    for key in ("split", "worst"):
                        P0, j, k, m1, m2, w, b, c1, c2, s, t = L[key]
                        self.assertTrue(P0 > 0 and j < k and m1 < m2 and s and t)
                        self.assertFalse(s & t)
                        self.assertEqual(max(c1 - m1, c2 - m2), w)
                        self.assertEqual(
                            (c1 == m1, c2 == m2), (bool(s >> b & 1), bool(t >> b & 1))
                        )
        self.assertEqual(counts, {None: 69, 2: 15, 3: 12, 5: 2, 6: 2, 7: 2, 62: 4})
        self.assertEqual(D["by_size"]["13"]["peak_only"], 28)
        self.assertEqual(
            D["receipts"]["79"]["claims"]["13"]["split"][:6],
            [259, 1, 13, 16117, 16127, 10],
        )
