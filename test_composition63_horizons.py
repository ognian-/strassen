"""Reapply physical operations and alternative observations to the LXIII receipts."""

import json
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
from unittest import TestCase


def archive(label, k=63):
    return json.loads(
        (
            Path(__file__).parent / f"artifacts/campaign{k}/horizons_{label}.json"
        ).read_text()
    )


class HorizonChecks(TestCase):
    def test_receipt_veto(self):
        data = archive("clock")["operation"]
        for n, h, x, guess, w, f, g in data["scores"]:
            self.assertEqual(w, h >= n)
            self.assertEqual(f, bool(x) != guess)
            self.assertEqual(f + g, 1)
            # Credit needed on each remaining subtree before the next instruction.
            for credit in (0, 1):
                options = [
                    a
                    for a in range(-1, 2 if credit else 0)
                    if all(
                        j == a or demand + (a != -1) <= credit
                        for j, demand in enumerate((2 * f, g))
                    )
                ]
                self.assertEqual(options, ([-1, 1] if g else [0]) if credit else [])
        for q in data["controls"]:
            self.assertEqual(q["delayed"], q["scale"] + 1)

    def test_roster(self):
        from composition.sixtyone import horizons_roster as R

        p = archive("clock")["issue"]
        raw, _sig, _, arrive = R.pur.alphabets()
        for row in p["tests"]:
            if row["seed"] == 9:
                self.assertIn(None, row["first"])
                continue
            self.assertEqual(row["seed"], 1)
            self.assertEqual(len(row["common"]), 38)
            for x, N, T in zip(p["raw"], row["neutral"], row["later"], strict=True):
                for _, middle, y, n in [N, *T]:
                    self.assertIn((1, middle), arrive)
                    self.assertEqual(len(R.pur.swaps(raw[x], raw[y])), n)
                    self.assertLessEqual(n, 3)
            for (g, x), (letter, trip) in zip(p["origins"], row["first"], strict=True):
                self.assertEqual(len(R.pur.swaps(raw[x], raw[letter[2]])), letter[3])
                a, b, c = (row["common"][j] for j in trip)
                self.assertTrue(a & ~b and b & ~a and c & ~(a | b))

    def test_exceptional_cycles(self):
        # A->B' are consecutive and X is on their cycle, Z on another.
        # Passing the old tokens in the proof reduces residual length by two.
        for n, i in product(range(3, 14), range(2, 13)):
            if i >= n:
                continue
            cycle = [*range(1, n), 0]
            tokens = [*range(n)]
            tokens[0], tokens[1], tokens[i] = 1, i, 0
            remaining = [tokens.index(k) for k in cycle]
            order = 0
            unvisited = set(range(n))
            while unvisited:
                t = next(iter(unvisited))
                while t in unvisited:
                    unvisited.remove(t)
                    t = remaining[t]
                order += 1
            self.assertEqual(order, 3)
        for r in archive("clock")["quotas"]["boards"]:
            d = r["n"]
            a = [1 if d == 5 else 5] + [4 * 3**i for i in range(d - 1)]
            for q, n, plan in r["checks"]:
                winning = q == [2, 3] if d == 5 else 5 not in q
                self.assertEqual(bool(plan), winning)
                self.assertEqual(bool(n), winning)
                if not plan:
                    continue
                x, y, keep, moves = plan
                self.assertEqual(keep, [j for j in range(d) if y[j] == a[j]])
                self.assertTrue(set(q) <= set(keep))

                def hist(x=x, y=y, d=d):
                    return [
                        sum((u - v) % 3**k == 0 for k in range(1, d + 1))
                        for u, v in zip(x, y, strict=True)
                    ]

                self.assertEqual(set(hist()[: d + 2]), set(range(d)))
                for i, j in moves:
                    y[i], y[j] = y[j], y[i]
                    self.assertLessEqual(hist().count(d), 1)
                    self.assertTrue(set(range(d)) <= set(hist()))
                self.assertEqual(Counter(hist()), dict.fromkeys(range(d), 2))

    def test_clock_denials(self):
        from composition.sixty import horizons_prime as lx

        cells = archive("gaps")
        live = archive("live")[0][1]
        self.assertEqual(len(live[0]), 2)
        _, _, names, plans = live[1]
        labels = dict(names)
        policy = {tuple(q[:4]): q[4:] for q in plans}
        p = archive("clock")["priorities"]
        for i, j, proof in p["tests"]:
            self.assertEqual([k for w, k, q in proof if "plans" in q], [-1])
            self.assertEqual([k for w, k, q in proof if w == 1], list(range(-1, 9)))
        word = lx.register()
        for block, offset in enumerate([73728, 90112]):
            r = lx.adv.windows(word, offset)
            a, b = p["gaps"][block]["read"]
            for h, k in [(64, 33), (128, 64)]:
                bill, l, u = lx.adv.boxes(r, h, k, 2)
                self.assertEqual(
                    bill, [[41293, 82784], [40791, 81400]][block][h == 128]
                )
                for i, j, proof in cells:
                    T = proof[0]
                    groups = {}
                    for y in range(128):
                        s = block * 128 + y in T["ordinary"]
                        w = int(r[y, j] - r[y, i]) in T["dry"]
                        groups.setdefault((s, w), []).append(y)
                        if h != 64:
                            continue
                        first, options = policy[j, block, s, w]
                        delta = int(r[y, b] - r[y, a])
                        z = labels[delta]
                        _, second, actions = next(o for o in options if o[0] == bool(z))
                        third = dict(actions)[z]
                        L, U = int(l[y, 31]), int(u[y, 31])
                        self.assertTrue(L <= first < second < third <= U + 2)
                        if (L, U) == (31, 33):
                            self.assertNotIn(32 + delta % 3, (first, second, third))
                    for ids in groups.values():
                        self.assertTrue((l[ids].max(0) <= u[ids].min(0)).all())
                    for s in (False, True):
                        ix = groups.get((s, False), []) + groups.get((s, True), [])
                        self.assertTrue((l[ix, :j].max(0) <= u[ix, :j].min(0)).all())

    def test_exterior_and_scalar(self):
        from composition.sixty.horizons_meta import scalar_probe, target
        from composition.sixtytwo.horizons_slots import tables

        rows = archive("meta")
        req = archive("slots", 62)
        earlier = {tuple(i): v for *i, v in req["plans"]}
        self.assertEqual(len(rows["studies"]), 54)
        failed = []
        for rec, K in zip(rows["studies"], rows["counts"], strict=True):
            i, j, s, n, p, t, ok, *_ = rec
            self.assertLessEqual(p, n)
            leaves = tuple(K[:2])
            M = target(3, leaves)
            l, r, d, _L, _R = scalar_probe(M, leaves, 9)
            self.assertEqual(l, r)
            self.assertEqual(l.bit_count(), d)
            self.assertTrue((9 & s).bit_count() % 2)
            self.assertEqual(
                d, sum(q for h, q in enumerate(K[2:], 1) if (h & 9).bit_count() % 2)
            )
            if not ok:
                self.assertEqual(K[s + 1], 1)
                self.assertEqual(p, t)
                failed.append(earlier[i, j])
        self.assertEqual(Counter(failed), {"pair": 9, "passes": 3})
        c, fees, visible, price = tables((0, 0), 0)
        _, p, q, _n, _a, _b, x, y, pairs = req["direct"]["0"]
        self.assertEqual(c - fees[p[0]] - fees[q[0]], 114)
        self.assertEqual(
            (price(tuple(p), (0, 0, 0)), price((0, 0, 0), tuple(q))), (x, y)
        )
        for t, z in pairs:
            self.assertTrue(visible(*t))
            self.assertEqual(price(tuple(p), tuple(t)), z)
        self.assertEqual([z for t, z in pairs], [120, 114, 114])

    def test_stocks(self):
        for row in archive("stocks"):
            order = [i for G in row["cuts"] for i in G]
            self.assertEqual(sorted(order), list(range(row["start"] + len(row["new"]))))
            self.assertEqual(row["triples"], sum(comb(len(G), 3) for G in row["cuts"]))
            self.assertEqual(
                row["pairs"], sum(len(G) * (len(G) - 1) for G in row["cuts"])
            )
            self.assertFalse(row["collision"])
        Q = archive("polar")
        self.assertEqual(Q["signed"], [8, [7]])
        self.assertEqual(Q["together"], [56, [3]])
        self.assertEqual([q[3] for q in Q["entries"][56:58]], [1, 2])
        for rows, intersection, n, d in Q["entries"]:
            self.assertEqual(bool(n), d == 1)
            self.assertEqual(
                set(intersection),
                set.intersection(
                    *[{a ^ b for a, b in combinations(g, 2)} for g in rows if g]
                ),
            )

    def test_ternary_deaths(self):
        for case in archive("sides"):
            k, t = case["k"], case["t"]
            H = [
                [int(i in group) for i in range(t)] + [(1 - len(group)) % 3]
                for group in case["pairs"]
            ]
            sides = case["sides"]
            self.assertEqual(len(case["rows"]), 2 * comb(k + t + 1, 2))
            for E, s, J, piv, c in case["rows"]:
                self.assertEqual(len(piv), len(J) - 1)
                keep = (set(range(k)) - set(J)) | {i + k for i in piv}
                self.assertFalse(keep & set(E))
                self.assertEqual(
                    c, k // 2 + 1 - sum(sides[i] == 0 for i in keep | set(E))
                )
                self.assertIn(c, (0, 1, 2))
                span = {
                    tuple(
                        sum(a * H[j][i] for a, i in zip(A, piv, strict=True)) % 3
                        for j in J
                    )
                    for A in product(range(3), repeat=len(piv))
                }
                self.assertEqual(len(span), 3 ** len(piv))
                for j in J:
                    if j % 2 == s:
                        self.assertIn(tuple(int(i == j) for i in J), span)
        for d, l, K, known, unknown, v in archive("bank")["contact"]:
            self.assertGreater(K, 0)
            for root, c in (known, unknown):
                self.assertTrue(0 < root < 1 and c < 0)

    def test_mixed_and_missing(self):
        Q = archive("menu")
        self.assertEqual(
            Q["one"]["cover"],
            [[12, 69, [0, 0, 0, 27]], [16, 24, [0, 0, 0, 12]], [4, 15, [0] * 4]],
        )
        for d, h, s, W in Q["tests"]:
            R = d + d % 2 - 3 * h
            self.assertEqual(
                s,
                max(0, R)
                + (R == 1)
                + (h == 0 and d % 4 == 2)
                + (h == 1 and d in (8, 12)),
            )
            for i, j in combinations(range(12), 2):
                self.assertGreaterEqual(
                    ((W[i] ^ W[j]) >> (s if i // 4 != j // 4 else 0)).bit_count(), d
                )
        for t, x, y in archive("lags")["collision"]:

            def moment(a, j, k, h, t=t):
                def at(l):
                    return a[l % 8] * t ** (l // 8)

                return sum(
                    at(i) * at(i + j) * at(i + h) * at(i + h + k) for i in range(8)
                )

            for j, k, h in product(range(0, 8, 2), range(0, 8, 2), (0, 4)):
                self.assertEqual(moment(x, j, k, h), moment(y, j, k, h))

    def test_switches(self):
        S = archive("axes")
        sm = S["small"]
        self.assertEqual(sm["exhaustive"], 292395)

        def check(v):
            for h, x in enumerate(v[1:], 1):
                self.assertTrue(any(x - a in v[:h] or a - x in v[:h] for a in v[:h]))

        for p, q in sm["programs"].items():
            check(q)
            self.assertTrue(all(x % int(p) for x in q[:-1]))
            self.assertEqual(q[-1] % int(p), 0)
        for r, u, v, q in S["plane"]["recipes"]:
            check(q)
            self.assertLessEqual(len(q), r + 3)
            self.assertIn(u, q)
            self.assertIn(v, q)
        self.assertEqual(
            S["plane"]["tops"], {"1": [4, 5], "2": [7, 8, 9], "3": [14, 15], "4": []}
        )
        self.assertIn(281, [x[0] for x in S["older"][0]])

    def test_travel(self):
        U = archive("travel")
        self.assertEqual(U["cuts"], {"8": 14, "9": 84, "10": 17, "11": 23})
        for plans in archive("full").values():
            for cap, (columns, w, orders, history) in plans.items():
                self.assertEqual(sum(m.bit_count() for t, m in orders), columns)
                self.assertTrue(all(m.bit_count() <= int(cap) for t, m in orders))
                self.assertEqual(len(w), 5)
                for word, v, n, price, damage in history:
                    self.assertGreaterEqual(n, 5400)
                    if price and damage is None:
                        self.assertGreaterEqual(price["columns"], columns)

    def test_paid_openings(self):
        from composition.sixtyone import horizons_envelope as E

        data = E.old(56, "rankflag")["masses"]
        trial = archive("flags")
        old = archive("flags", 62)["lines"]
        opt = trial["optimistic"]
        for A, T, u, w in opt["free"]:
            self.assertLess(u * E.M, 10289 * w)
        for p, q, first, second, limit in opt["four"]:
            self.assertLessEqual(second, first)
            self.assertLess(second * E.M, limit)
        for p, q, bound in trial["tariffs"]:
            self.assertEqual(
                bound, min(x * p + y * q for a, b, c, d, i, x, y, t in old)
            )

        def cost(rows, w, k):
            if w == "stop":
                self.assertTrue(E.pure(rows))
                return (0, 0)
            if w == "last":
                return 0, E.weight(rows)
            i, m, a, b = w
            self.assertGreater(k, 0)
            self.assertIn(i, range(1, 6))
            yes, no = E.flag(rows, i - 1, m)
            x, y = cost(yes, a, k - 1)
            u, v = cost(no, b, k - 1)
            return E.weight(rows) + x + u, y + v

        def verify(i, x, y, receipt):
            sites, (a, b) = E.ARMS[i]
            rows = E.group(data, sites)
            m, p, q = receipt
            groups = [[], []]
            for z, n in rows:
                bit = (m >> (4 * (z[a - 1] - 1) + z[b - 1] - 1)) & 1
                groups[bit].append((z, n))
            X, Y = cost(groups[1], p, 3)
            U, V = cost(groups[0], q, 3)
            self.assertEqual((x, y), (X + U, Y + V))

        for *_, i, x, y, t in old:
            verify(i, x, y, t)
        for i, masks, r in trial["repairs"]:
            for x, y, t in r:
                self.assertIn(t[0], masks)
                verify(i, x, y, t)
        from fractions import Fraction
        from itertools import pairwise

        E4 = archive("exact")
        costs = E4["prices"]
        for x, y, i, t in costs:
            verify(i, x, y, t)
        self.assertEqual(len(costs), 6)
        self.assertEqual(E.M - min(t[1] for t in costs), 25017)
        crossings = [
            str(Fraction(y - v, u - x)) for (x, y, *_), (u, v, *_) in pairwise(costs)
        ]
        self.assertEqual(crossings[::-1], E4["corners"])
        self.assertEqual(E4["corners"][:2], ["137/8830", "72/3701"])
        for probes, trials in E4["history"]:
            for i, full, size, *points in trials:
                if full == 65535:
                    for (_, _, price), actual in zip(
                        probes, points[::2][: len(probes)], strict=True
                    ):
                        self.assertGreaterEqual(actual, price)
