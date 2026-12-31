"""Common-choice tests on physical lags, stocks, sections and warning menus."""

import json
from itertools import combinations as choose
from itertools import combinations_with_replacement, product
from math import comb, gcd
from unittest import TestCase

from composition.sixty import lag, lagpure, lagsections, lagstock, lagwarning


def get(name, campaign=60):
    return json.loads((lag.ARCHIVE / f"campaign{campaign}/{name}.json").read_text())


def ball(word, length, f, e):
    """Report the surviving coordinates and their values."""
    for erasures in choose(range(length), e):
        mask = (1 << length) - 1 - sum(1 << j for j in erasures)
        for t in range(f + 1):
            for flipped in choose([i for i in range(length) if mask >> i & 1], t):
                yield mask, (word & mask) ^ sum(1 << j for j in flipped)


def check_cartesian(test, words, length, f, e):
    reports = {}
    for i, w in enumerate(words):
        for y in ball(w, length, f, e):
            rows, cols = reports.setdefault(y, (set(), set()))
            rows.add(i // 3)
            cols.add(i % 3)
    test.assertTrue(all(max(len(a), len(b)) < 3 for a, b in reports.values()))


class TestLag(TestCase):
    def test_clients(self):
        obj = get("lag")["physical"]
        slots = lag.starts()
        self.assertEqual(len(slots), 94)
        self.assertEqual(sum(map(len, slots.values())), 1894)
        self.assertEqual(obj["blocked_at_one"][3:], [[35, 47], [20], [15, 41, 50]])
        self.assertEqual(len(obj["minimal_triples"]), 6)
        self.assertEqual(
            [x[:3] for x in obj["late"]],
            [[0, 26, 606], [1, 20, 776], [2, 13, 456], [3, 1, 56]],
        )
        self.assertEqual(sum(len(x[4]) for x in obj["late"]), 7)
        for price, _, _, covers, clique in obj["late"]:
            self.assertEqual(len(covers), len(clique))
            for i, j in choose(clique, 2):
                x, y = [obj["classes"][u]["late_minima"] for u in (i, j)]
                self.assertFalse(any(menu in y for menu in x))
            for i in clique:
                self.assertEqual(len(obj["classes"][i]["late_minima"][0]), price)
        for row in obj["classes"]:
            for word, origin in zip(row["orbits"], row["starts"], strict=True):
                self.assertIn(origin, slots[word])
            price = len(row["late_minima"][0])
            self.assertTrue(any(x in row["late_minima"] for x in obj["late"][price][3]))
            if not price:
                continue
            (a, A), (b, B) = map(lag.panels, row["orbits"])
            self.assertEqual(a, b)
            self.assertEqual(
                row["timely_distance"],
                [
                    sum(x != y for x, y in zip(t, u, strict=True))
                    for t, u in zip(A, B, strict=True)
                ],
            )
            for menu, (i, j, k, l, r) in row["late_collisions"]:
                x = list(sum((A[z] for z in menu), ()))
                y = list(sum((B[z] for z in menu), ()))
                x[i], x[j] = x[j], x[i]
                y[k], y[l] = y[l], y[k]
                del x[r], y[r]
                self.assertEqual(x, y)
            total = sum(comb(5 + t, t) for t in range(1, price + 1))
            self.assertEqual(
                len(row["late_minima"]) + len(row["late_collisions"]), total
            )
        self.assertEqual(get("lag")["terminal"]["prefixes"], 38)

    def test_contact_residues(self):
        old = get("shelves", 59)["optimal"]
        indices = get("calibrations_joint", 58)[-1]["indices"]
        d = get("lagstock")
        self.assertEqual(d["slots"], 776)
        self.assertEqual(d["menus"], [x for x, _ in old])
        self.assertEqual(d["rejects"], [[i for i, _, _ in L] for _, L in old])
        for slot, g, values, picks in d["trials"] + d["unions"]:
            self.assertEqual(g, indices[slot])
            lookup = dict(zip(d["addresses"], values, strict=True))
            for (stock, costs), hit in zip(old, picks, strict=True):
                self.assertEqual(hit, [a for a in stock if gcd(g, lookup[a]) == 1])
                self.assertEqual(bool(hit), slot not in [s for s, _, _ in costs])
                if hit:
                    continue
                answers = next(L for s, _, L in costs if s == slot)
                self.assertEqual(
                    answers,
                    [
                        [a, b]
                        for a, b in choose(stock, 2)
                        if gcd(g, lookup[a], lookup[b]) == 1
                    ],
                )
        for i, group in enumerate(lagstock.CLASSES):
            for s in group:
                self.assertEqual(
                    [j for j in lagstock.SELECTED if s in d["rejects"][j]],
                    [lagstock.SELECTED[i]],
                )

    def test_three_word_formula(self):
        n = 4
        for f, e in product(range(2), range(4)):
            reports = [set(ball(w, n, f, e)) for w in range(16)]
            for x, y in combinations_with_replacement(range(16), 2):
                fits = (
                    max(x.bit_count(), y.bit_count(), (x ^ y).bit_count()) <= 2 * f + e
                    and (x | y).bit_count() <= 3 * f + e
                )
                self.assertEqual(fits, bool(reports[0] & reports[x] & reports[y]))

    def test_silence(self):
        for f, e in product(range(3), range(1, 5)):
            t = f + (e + 3) // 3
            length = 2 * f + e + 1 + t
            full = (1 << length) - 1
            words = [full ^ (((1 << t) - 1) << (k * t)) for k in range(3)]
            R = [set(ball(x, length, f, e)) for x in words]
            self.assertFalse(set.intersection(*R))
            self.assertFalse(set(ball(0, length, f, e)) & set.union(*R))

    def test_joint(self):
        obj = get("lag")["joint"]
        self.assertEqual(obj["triangle"], lag.triangle_test())
        self.assertEqual(obj["triangle"], [84, 48, 181])
        self.assertEqual(sum(p is None for _, p in obj["transversal"]), 5)
        for f in range(3):
            words = [
                a | sum(b << (4 + 3 * t) for t in range(f))
                for a, b in zip(obj["base"], obj["repeat"], strict=True)
            ]
            check_cartesian(self, words, 4 + 3 * f, f, 2)
        q = obj["two_intact"]
        self.assertEqual(q["size_counts"], [1, 256, 3735, 9705, 1992, 72, 0])
        words = [
            sum((x >> i & 1) << j for j, x in enumerate(q["five"])) for i in range(9)
        ]
        check_cartesian(self, words, 5, 0, 3)
        responses = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0), (2, 2, 2)]
        for t in product(range(3), repeat=3):
            self.assertTrue(
                any(all(x != y for x, y in zip(t, s, strict=True)) for s in responses)
            )

    def test_distance_blocks(self):
        for size in (6, 7):
            simplex = [
                sum(((x & y).bit_count() % 2) << j for j, y in enumerate(range(1, 8)))
                for x in range(size)
            ]
            self.assertEqual({(a ^ b).bit_count() for a, b in choose(simplex, 2)}, {4})
        splits = list(choose(range(1, 6), 2))
        names = [
            sum(int(not a or a in pair) << j for j, pair in enumerate(splits))
            for a in range(6)
        ]
        self.assertEqual({(a ^ b).bit_count() for a, b in choose(names, 2)}, {6})
        for d in range(1, 55):
            for k, sep, cost, tail in [
                (6, 6, 10, [0, 3, 4, 6, 7, 9]),
                (7, 4, 7, [0, 3, 4, 6]),
            ]:
                q, r = divmod(d, sep)
                size = (k // 2) * ((k + 1) // 2)
                self.assertEqual(
                    q * cost + tail[r],
                    (comb(k, 2) * (d + d % 2) + size - 1) // size - d % 2,
                )


class TestLargerFamilies(TestCase):
    def test_six(self):
        names = get("lagsections")
        self.assertEqual(json.loads(json.dumps(lagsections.run())), names)
        for i, s in enumerate(names["states"]):
            client = {t for t in range(6) if s >> t & 1}
            refused = 0
            for j, label in enumerate(lagsections.LABELS):
                b, c, d = map(int, label)
                if b not in client and not {c, d} <= client:
                    refused |= 1 << j
            self.assertEqual(refused, names["jones"][i])
        self.assertEqual(names["failed"], [31, 47, 55, 63])
        for demands in range(64):
            expected = (demands & 7) != 7 or (demands >> 3).bit_count() <= 1
            for name in ("jones", "shelves"):
                self.assertEqual(expected, any(not s & demands for s in names[name]))
        self.assertEqual(
            [names["bills"][k][0] for k in ("individual", "triples", "all")],
            [8, 17, 27],
        )
        for private, cols, splits in names["private"].values():
            k = len(private)
            self.assertEqual(cols, comb(k - 1, k // 2 - 1))
            for a, b in choose(splits, 2):
                self.assertEqual(
                    {(a >> i & 1, b >> i & 1) for i in range(k)},
                    set(product(range(2), repeat=2)),
                )

    def test_noisy_prices(self):
        old = get("upgrade")
        for group, (early, late) in {
            "first": (397, 371),
            "advanced": (392, 366),
        }.items():
            data = old[group]
            proof = get("lagwarning")[group]
            self.assertEqual(lagwarning.analyze(data), proof)
            self.assertEqual(lagpure.audit(data, proof), get("lagpure")[group])
            self.assertEqual(proof["early"][0], early)
            self.assertEqual(proof["late"][0], late)
            rights = lagwarning.rights(data)
            for x, cap, packages in proof["packings"]:
                # Every bin consists of genuinely pairwise disjoint menu sets.
                remainder = set()
                for package in packages:
                    allowed = set()
                    for i in package:
                        M = {j for j, t in rights.items() if t >> i & 1}
                        self.assertGreater(len(M), 1)
                        self.assertFalse(M & allowed)
                        self.assertNotIn(x, M)
                        self.assertNotIn(i, remainder)
                        remainder.add(i)
                        allowed.update(M)
                forced = rights.get(x, 0).bit_count()
                self.assertEqual(
                    cap, forced + sum(min(len(b), 3 - int(x >= 0)) for b in packages)
                )
                self.assertLessEqual(cap, 432 - late)
            for triple in proof["late"][1]:
                a, b, c = triple
                self.assertEqual(
                    (rights[a] | rights[b] | rights[c]).bit_count(), 432 - late
                )
        for D in range(1, 16):
            words = [
                sum(x << (3 * i) for i in range(D // 2))
                | ((j << (3 * (D // 2))) if D % 2 else 0)
                for j, x in enumerate((0, 3, 5, 6))
            ]
            self.assertEqual(min((a ^ b).bit_count() for a, b in choose(words, 2)), D)
            self.assertEqual(max(words).bit_length(), (3 * D + 1) // 2)


class TestAllBudgets(TestCase):
    def test_saturated(self):
        old = get("upgrade")
        zero = {"first": 31, "advanced": 61}
        inner = {"first": (62, 60), "advanced": (59, 27)}
        for name, (u, v, a, b) in {
            "first": (15, 41, 62, 18),
            "advanced": (16, 45, 59, 16),
        }.items():
            obj = get("lagcurve")[name]
            masks = old[name]["reserve"]["served_masks"]
            offers = {
                i: m | ((m << 72) if i.bit_count() == 4 else 0)
                for i, m in enumerate(masks[:63])
                if m
            }
            supports = [
                sum(1 << j for j, s in offers.items() if s >> r & 1) for r in range(144)
            ]
            C = lagwarning.groups(supports)
            S = offers[a] | offers[a] << 72
            self.assertEqual(max((h & ~S).bit_count() for h in offers.values()), u)
            self.assertEqual((offers[zero[name]] & ~S).bit_count(), u)
            self.assertEqual(max(((h | k) & S).bit_count() for h in C for k in C), v)
            x, y = inner[name]
            self.assertEqual(((offers[x] | offers[y]) & S).bit_count(), v)
            p = obj["certificate"]
            self.assertEqual(p["tested"], 1 << b)
            self.assertEqual(
                [
                    (i, x - y)
                    for i, (x, y) in enumerate(
                        zip(p["limits"], p["clean"], strict=True)
                    )
                    if x != y
                ],
                [(2, 3)] if name == "first" else [],
            )
            for family in p["bins"]:
                assigned = 0
                for bag in family:
                    seen = 0
                    self.assertFalse(assigned & bag)
                    assigned |= bag
                    for j, t in enumerate(supports):
                        if bag >> j & 1:
                            self.assertFalse(t & seen)
                            seen |= t
                self.assertEqual(
                    assigned,
                    sum(1 << j for j, t in enumerate(supports) if t.bit_count() > 1),
                )
            for i, chosen in enumerate(obj["first"]):
                self.assertTrue(all(masks[j] >> i & 1 for j in chosen))
            self.assertEqual(sum(len(s) == 2 for s in obj["first"]), p["limits"][2])
            self.assertEqual(p["clean"][9], 92 if name == "first" else 93)

    def test_channel(self):
        from composition.sixty import lagfive, lagwalsh

        proof = get("lagfive")
        self.assertEqual(json.loads(json.dumps(lagfive.run())), proof)
        self.assertEqual(proof["report"]["menus"], [31, 47, 55, 59, 62])
        self.assertEqual(
            proof["report"]["minimal"], [[51, [1003]], [52, [1019]], [53, [1019]]]
        )
        for (x, y), (u, v) in choose(proof["twice"], 2):
            self.assertTrue(not set(x) & set(u) or not set(y) & set(v))
        receiver = get("lagwalsh")
        self.assertEqual(json.loads(json.dumps(lagwalsh.run())), receiver)
        old = get("pentagon", 59)
        four = list(choose(range(5), 4))
        for t in (old["r"], old["s"]):
            for P in four:
                span = {0}
                for j in P:
                    span |= {v ^ t[j] for v in span}
                self.assertEqual(len(span), 16)
        m = receiver["pair_masks"]
        for (s, t), (u, v) in choose(receiver["optimal_code"], 2):
            self.assertFalse(m[s] & m[u] and m[t] & m[v])
        self.assertEqual(len(receiver["fixed_cycle"]), 10)
        self.assertEqual(receiver["free"], 1440)
        self.assertEqual(
            sorted(x for _, x, _ in receiver["offers"]), [50] * 21 + [51] * 5 + [53] * 6
        )
        for extra, score, _ in receiver["offers"]:
            if len(extra) == 3:
                i, j = set(receiver["diagonal"]) - set(extra)
                self.assertEqual(score, 50 if m[i] & m[j] else 51)
