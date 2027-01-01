"""Cross-check event prices against the original physical observations."""

from unittest import TestCase

from composition.fiftyseven.rightsets import read
from composition.sixty.rightsets_matrix import Board
from composition.sixtythree.rightsets_reserve import marginals
from composition.sixtythree.rightsets_round import layouts, tariffs
from composition.sixtytwo.rightsets_outage import P, T, native, requirements, routed


class Policies(TestCase):
    def test_receipt(self):
        old = read("rightsets_receipt", 62)["cuts"]["records"]
        data = read("rightsets_signal", 63)
        self.assertEqual(len(data["labels"]), 110)
        for (i, j, A, _), v in zip(old, data["labels"], strict=True):
            for shared, (n, _, policy, table) in enumerate(v["policies"]):
                expected = {
                    r: [d for d, t in enumerate(A, 6) if (r ^ t).bit_count() <= 1]
                    for r in range(32)
                }
                self.assertEqual(
                    {r for r, z in expected.items() if z}, set(dict(table))
                )
                for r, z in table:
                    for m, d in enumerate(policy):
                        if (m ^ z).bit_count() <= int(not shared or r in A):
                            self.assertIn(
                                d, set(range(6, 17)) - {i, j} - set(expected[r][:-1])
                            )
                self.assertEqual(len(policy), 1 << n)
        for v in data["reactive"]:
            self.assertEqual(len(v["cells"]), 15)
            self.assertEqual(v["edits"], 72)
            self.assertEqual(
                [S for S, b in v["restricted"] if len(S) == 3 and b == 7], [[1, 2, 6]]
            )

    def test_repeated(self):
        data = read("rightsets_reserve", 63)
        X = read("rightsets_matrix", 60)["clients"]
        P = dict(data["matrix"]["support"])
        self.assertEqual(marginals(P), X["marginals"])
        self.assertEqual(
            min(sum(not U >> i & 1 for i in P) for a, b, U, _ in X["losing"]), 4
        )
        self.assertEqual(data["matrix"]["controls"], [[0, 0], [7737, 1]])
        pairs = read("rightsets_clients", 61)["clients"]
        C = read("rightsets_quotas", 62)["clients"]["competitors"]
        for (h, m, D, _), (p, t, L) in zip(data["attendance"], C, strict=True):
            self.assertEqual((h, m), (p, t))
            for z, k, _, count, H, _, prices in D:
                self.assertEqual(4 + 4 * z, count)
                self.assertEqual(k, len({x for p in H for x in p}))
                masks = [1 << pairs.index(p) for p in H]
                self.assertEqual(prices, [sum(bool(u & v) for u in masks) for v in L])
                self.assertEqual(
                    min(sum(bool(u & v) for u in set(masks)) for v in L), z
                )
                self.assertGreater(min(prices), z)

    def test_round(self):
        old = read("rightsets_round", 63)
        self.assertEqual(old["fold"]["states"], 1304)
        for D in ({0, 1}, {0, 14}, {12, 26}):
            for u in D:
                for a in layouts(D):
                    for y in a:
                        self.assertLessEqual(
                            min(tariffs(a, b) for b in layouts(D ^ {u, y})), (3, 4)
                        )
        I = old["inspection"]
        for kind, plans, W in I["plans"]:
            self.assertEqual(len(W), kind + 1)
            for name, d, c, f, S in plans:
                flags = 0
                paid = late = 0
                for bit, row, times in S:
                    used = [r for i, r in enumerate(I["actions"]) if row >> i & 1]
                    paid += len(used)
                    actual = [0] * 16
                    for t, (born, vec, end, _) in zip(times, used, strict=True):
                        self.assertGreaterEqual(t, born)
                        self.assertLessEqual(
                            t, min(15, end - 2 + kind if kind else born)
                        )
                        late += t != born
                        for h in range(t, 16):
                            actual[h] ^= vec
                    goal = 0
                    for born, vec, end, v in I["actions"]:
                        if v & bit:
                            goal ^= vec
                    self.assertEqual(actual[-1], goal)
                    flags |= sum(bool(r & ~goal) << i for i, r in enumerate(actual))
                self.assertEqual([flags, paid, late], [f, I["paid"] + c - 44, d])
                if name == "split":
                    self.assertEqual(c, 46)
                    self.assertGreater((f & ~(f << 1)).bit_count(), 1)

    def test_pair(self):
        old = read("rightsets_outage", 62)
        ext = read("rightsets_pair", 63)
        for z, y, x in zip(
            ext["pairs"],
            old["routes"],
            read("rightsets_programs", 61)["exchange"],
            strict=True,
        ):
            orders = [range(len(x["permutation"])), x["permutation"]]
            for k, (p, t) in enumerate(zip(y["routing"], orders, strict=True)):
                R, w = routed(p, t)
                cols, cuts = requirements(R, w, z["p"])
                for force in [k, 2]:
                    for m, r in enumerate(z["routes"][force], 1):
                        menu = [tuple(e) for e in r["menu"]]
                        self.assertEqual(r["cost"], len(menu))
                        if k == force:
                            self.assertEqual(
                                sum(e not in set(native(R)) for e in menu),
                                r["external"],
                            )
                        self.assertTrue(
                            all(sum(u in d for u in menu) >= m for d in cuts)
                        )
                        for col in cols:
                            rest = {i for i, v in enumerate(col) if not v}
                            self.assertEqual(
                                rest,
                                {
                                    a
                                    for i, j, d in menu
                                    if {i, j} <= rest
                                    for a in (i, j)
                                },
                            )
        for i, S, full, k, trees, V in read("rightsets_outage", 63)["windows"]:
            if not trees:
                continue
            self.assertEqual(k, 2)

            def visit(t, bits, seen, half, full=full):
                if isinstance(t, int):
                    self.assertEqual(1 << t, bits)
                    return
                j, u, w, a, b = t
                orig = bits if full else half
                for L, c in (u, w):
                    q = T[j]
                    for r in L:
                        self.assertNotIn(P[r], seen)
                        seen = seen | {P[r]}
                        q ^= T[r]
                    self.assertEqual(q & orig, c * orig)
                visit(a, bits & T[j], seen, half)
                visit(b, bits & ~T[j], seen, half)

            for tree, F in zip(trees, (T[i], 65535 ^ T[i]), strict=True):
                visit(tree, F, {P[j] for j in [i, *S]}, F)

    def test_traversals(self):
        b = Board()
        old = read("rightsets_crest", 63)["tests"]
        for R in old:
            a, d = R["pair"]
            schedule = []
            for l, r, commands in R["panel"]:
                order = list(b.order)
                background = [x for i, x in enumerate(order) if i not in (a, d)]
                self.assertEqual(len(commands), R["limit"])
                dates = []
                for t, k in enumerate(commands, 1):
                    self.assertLessEqual(b.cross(order, k)[0], R["fee"])
                    order[k], order[k + 1] = order[k + 1], order[k]
                    if [x for x in order if x in background] != background:
                        dates.append(t)
                self.assertEqual(dates, list(range(l, r + 1)))
                order[d], order[a] = order[a], order[d]
                self.assertEqual(tuple(order), b.order)
                schedule.append(r)
            self.assertTrue(
                all(any(l <= t <= r for t in schedule) for l, r in R["intervals"])
            )
        demo = next(q for q in old if q["pair"] == [0, 7])
        self.assertEqual([(a, b) for a, b, v in demo["panel"]], [(8, 10), (11, 13)])

    def test_menu(self):
        from composition.sixtythree.rightsets_palette import fragments, m

        out = read("rightsets_palette", 63)
        self.assertEqual(len(out["rows"]), 72)
        self.assertEqual(sum(price == one for *_, price, one, _ in out["rows"]), 32)
        self.assertEqual(sum(z == 1 for i, z, Y in out["cross"]), 16)
        p = read("rightsets_bins", 62)
        V = next(V for i, b, V in p["policies"] if i == 85 and b == 5)
        self.assertEqual(V[:2], [516, 0])
        M = m.Game()
        B = M.fork(M.top, 516)[-1]
        self.assertEqual(B.bit_count(), 36)
        self.assertIn(
            [516, B, 507, 254, 0], read("rightsets_marks", 61)["dead"]["outside"]
        )
        seq = iter(fragments(M, V)[-1])

        def visit(g, u, w, c, due, d):
            x = next(seq)
            if not x:
                return
            if x == -2:
                for _ in range(2):
                    visit(g, u, w, c, due, d)
                return
            k = next(seq)
            _, z, e, _, nc, nd = m.options(x, w, c, due, bool(u & x), d, M.b, k, 0)
            self.assertEqual((z, e), (0, 0))
            if d == 2:
                self.assertEqual(x, 264)
            for q in M.fork(g, x):
                visit(q, x if u & x else u | x, k, nc, nd, d - 1)

        visit(B, 516, 0, 0, 3, 4)
        self.assertIsNone(next(seq, None))

    def test_strict_gains(self):
        a = read("rightsets_exit", 63)
        self.assertEqual([a["graph"][k] for k in ("peak", "size")], [19, 128])
        for x, t, n in zip(a["colors"], [22, 13, 44], [1, 4, 11], strict=True):
            d, _, known = x["original"]
            self.assertEqual(sum(len(w) for *_, w in x["changing"]), t)
            gains = [L for _, _, _, _, _, k, _, Q in x["changing"] if k < d for L in Q]
            self.assertEqual(len(gains), n)
            for L in gains:
                self.assertEqual(L.bit_count(), 82 - d)
                self.assertTrue(any(L & v == v for v in known))

    def test_pressure(self):
        D = read("rightsets_exit", 63)["colors"]
        for A, B, h in zip(
            read("rightsets_pressure", 63), D, (125, 124, 129), strict=True
        ):
            self.assertEqual(A["control"][3], h)
            self.assertEqual(
                [(t, m) for _, t, *_, Q in B["changing"] for m in Q],
                [(t, m) for t, m, *_ in A["rows"]],
            )
            for t, m, c, b, z, U, S in A["rows"]:
                self.assertEqual((b, z, S, c + len(set(U))), (129, True, [], 129))
