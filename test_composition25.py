"""Independent arithmetic and state checks for the XXV shared experiments."""

import unittest
from collections import Counter
from functools import cache, reduce
from itertools import product
from math import factorial, prod
from operator import and_

from composition.campaign25 import ARCHIVE, PANELS
from composition.twentyfive import square, lifts, rotations, comparisons, targets
from composition.twentyfive.common import get as prior, XXIII
from composition.twentyfour.paired import inverse, rank3
from composition.twentyfour.dispatch import groups
from composition.twentyfour.targets import apply, permute
from composition.twentythree.execution import evaluate
from composition.twentyfour.slack import classify


@cache
def get(k):
    return prior(k, ARCHIVE)


class Square(unittest.TestCase):
    def test_strata(self):
        z = get("square")
        self.assertEqual(len(z["transport"]), 308)
        self.assertEqual(len(z["representatives"]), 13)
        self.assertEqual(sum(len(v) for _, v in z["identities"]), 16419)
        self.assertEqual(z["controls"], square.controls())
        self.assertEqual(classify(prior("family")["curve"]["coefficients"]), "conic")
        for label, rows in z["strata"].items():
            unit, size = map(int, label.split("/"))
            n = 16 - unit
            p = 6 if unit else 8
            self.assertEqual(
                sum(r[0] for r in rows),
                factorial(n) // (factorial(n - 2 * p) * 2**p * factorial(p)),
            )
            self.assertEqual(
                [len(rows), *[sum(t) for t in list(zip(*rows))[:5]]], z["totals"][label]
            )
            if size != 8:
                self.assertTrue(all(not r[2] for r in rows))
            for r in rows:
                chosen = [u for v in r[5:] for u in divmod(v, 16)]
                self.assertEqual(len(set(chosen)), 2 * p)
                if unit:
                    self.assertNotIn(0, chosen)

    def test_multiply_identities(self):
        z = get("square")
        square.verify(z)
        for (r, c), (den, terms) in zip(
            z["representatives"], z["identities"], strict=True
        ):
            # Second reconstruction by encoding monomials as packed degrees.
            self.assertLess(max(map(len, terms)), 15)
            eq = []
            for a, b in product(r, c):
                eq.append(
                    [(0, -1)]
                    + [
                        (
                            (16**x if x else 0) + 16 ** (16 + y),
                            (-1) ** (x & y).bit_count(),
                        )
                        for x, y in product(a, b)
                    ]
                )
            polynomial = Counter()
            for i, k, *w in terms:
                u = sum(16**x for x in w)
                for v, h in eq[i]:
                    polynomial[u + v] += k * h
            self.assertEqual({k: v for k, v in polynomial.items() if v}, {0: den})

    def test_transports(self):
        z = get("square")
        visits = Counter()
        for j, c, index, f, g in z["transport"]:
            visits[j] += 1
            r, t = z["representatives"][index]
            self.assertEqual(
                sorted(c), sorted(16 * min(g[x], g[y]) + max(g[x], g[y]) for x, y in t)
            )
            self.assertEqual(
                {frozenset(s) for s in r}, {frozenset((f[x], f[y])) for x, y in r}
            )
            for a in range(16):
                for b in range(16):
                    self.assertFalse(
                        (
                            ((f[a] ^ f[0]) & b).bit_count()
                            + (a & (g[b] ^ g[0])).bit_count()
                        )
                        % 2
                    )
        self.assertEqual(
            [visits[i] for i in range(33)], [r[4] for r in z["strata"]["0/8"]]
        )


class Frames(unittest.TestCase):
    def test_tower(self):
        z = get("lifts")
        self.assertEqual(len(z["61"][0][1]["duals"]), 4)
        for i, k in ((3, 4), (4, 4), (5, 3)):
            _, r = z["186"][i]
            self.assertEqual(len(r["kernel"]), k)
            for s, n, m, live in r["levels"]:
                self.assertEqual(
                    (n, m, len(live)), (4 ** (s - 1) * 2 ** (k - 2), 4 ** (s - 1), 4)
                )
            t = r["exact"]
            expected = lifts.c.replay(lifts.c.SHAPE, t)
            for u, v in [(2, 4), (0, 128), (294, 1002)]:
                q = lifts.family(t, r["pair"], u, v, 4096)
                self.assertEqual(
                    [x % 4096 for x in lifts.c.replay(lifts.c.SHAPE, q)], list(expected)
                )

    def test_common_corrections(self):
        panels = get("paired")
        blocked = 0
        changed = 0
        for key, rows in prior("lifts", XXIII)["cuts"].items():
            for d, tests in zip(
                (t["best"] for t in rows if t["best"]), panels[key], strict=True
            ):
                P = d["projection"]
                B = d["frames"]
                for mode, r in enumerate(tests):
                    if "blocked" in r:
                        blocked += 1
                        self.assertEqual(mode, 0)
                        h, cols, n = r["blocked"]
                        span = [[(u & B[h][j]).bit_count() for u in P] for j in cols]
                        for j in cols:
                            for i in range(64):
                                if all(b[j] >> i & 1 for b in B):
                                    span.append([u >> i & 1 for u in P])
                        self.assertEqual(rank3(span), n)
                        self.assertLess(n, len(cols))
                        continue
                    if mode:
                        changed += len(r["edits"])
                    for h, b in enumerate(B):
                        a = [[(u & x).bit_count() for x in b] for u in P]
                        self.assertEqual(rank3(a), r["ranks"][h])
                        for j, i, mask, e in r["edits"]:
                            self.assertIn(e, (-1, 1))
                            if not mode:
                                self.assertEqual(mask, 255)
                            self.assertEqual(mask >> h & 1, b[j] >> i & 1)
                            for k, u in enumerate(P):
                                a[k][j] += e * 256 * (b[j] >> i & 1) * (u >> i & 1)
                        self.assertEqual(inverse(a, 20736)[0], r["det"][h])
        self.assertEqual((blocked, changed), (12, 62))

    def test_repair_counts(self):
        z = get("transport")
        masks = []
        for *_, mask, t in z["records"]:
            masks.append(mask)
            self.assertEqual(
                mask, sum(1 << j for j, (n, d, e) in enumerate(t["repairs"]) if n)
            )
            for n, d, e in t["repairs"]:
                self.assertEqual(bool(n), bool(e))
                self.assertEqual(n % (6 << 2 * (t["dimension"] - d)), 0)
        self.assertEqual(
            (len(masks), reduce(and_, masks), sum(map(int.bit_count, masks))),
            (115, 12320, 1675),
        )


class Disclosure(unittest.TestCase):
    def test_state_layers(self):
        opts = prior("dispatch")["cells"]
        for k, width in [(1, 273), (2, 482)]:
            p = get("fold")["horizon"][str(k)]
            groups0 = p["maximal"]
            uses = Counter(x for g in groups0 for x in g)
            private = [
                next(x for x in g if uses[x] == 1)
                for g in groups0
                if any(uses[x] == 1 for x in g)
            ]
            self.assertEqual(len(private), width)
            words = [z for z in range(512) if z.bit_count() <= k]
            # The private masks may need a higher-order conflict, so compare
            # every compatible pair to the union of the maximal groups.
            pairs = {
                (min(x, y), max(x, y)) for g in groups0 for x in g for y in g if x != y
            }
            self.assertEqual(len(pairs), p["pairs"])
            for i, x in enumerate(private):
                for y in private[:i]:
                    self.assertTrue(
                        any(not row[x | z] & row[y | z] for z in words for row in opts)
                    )
            layers = p["layers"]
            self.assertEqual(sorted(sum(layers[0][0], [])), list(range(512)))
            for h, (states, edges) in enumerate(layers):
                self.assertLessEqual(len(states), width)
                for i, t in enumerate(states):
                    self.assertTrue(all(reduce(and_, (r[x] for x in t)) for r in opts))
                    if h < k:
                        self.assertEqual(len(edges[i]), 9)
                        for j, a in enumerate(edges[i]):
                            self.assertTrue(
                                {x | 1 << j for x in t} <= set(layers[h + 1][0][a])
                            )

    def test_all_thresholds(self):
        d = get("dispatch")
        opts = prior("dispatch")["cells"]
        for x, r in enumerate(d["records"]):
            self.assertEqual(set(r["edits"]), {x} | {x | 1 << j for j in range(9)})
            self.assertEqual(
                groups([[a[t] for t in r["edits"]] for a in opts]), r["fixed"]
            )
            self.assertEqual(min(r["profiles"]), r["best"])
            for j in r["ties"]:
                for y in r["edits"]:
                    for side in [opts[:j], opts[j:]]:
                        n = len(groups([[z[y]] for z in side]))
                        self.assertLessEqual(n, 2 ** (r["best"][0] - 1))
        self.assertEqual(
            [x for x, r in enumerate(d["records"]) if len(r["fixed"]) > 4],
            [254, 375, 471, 477, 502],
        )

    def test_action_sequences(self):
        d = get("targets")
        self.assertEqual((len(d["unique"]), len(d["links"])), (51, 150))
        self.assertEqual(prod(v for x, v in d["chain"]), 2 * factorial(8) ** 2)
        for a, b, c in d["links"]:
            self.assertEqual(
                targets.after(targets.unpack(b), targets.unpack(a)), targets.unpack(c)
            )
            self.assertTrue(
                all(apply(b, apply(a, i)) == apply(c, i) for i in range(2450))
            )
        for x, y, p, n, *_ in prior("targets")["records"]:
            paths = next(t for a, b, t in d["by"] if (x, y) == (a, b))
            self.assertIn([permute(p, x), permute(p, y), n], paths)

    def test_retention(self):
        for d in get("rotations"):
            k = d["k"]
            for name, (cost, items) in d["costs"].items():
                kind, cycle, plus, fee = name.split("/")
                for ids, extra, pay in items:
                    self.assertTrue(all(j in g for j, g in zip(ids, d["options"])))
                    sets = [rotations.keys(d["paths"][j])[kind == "wire"] for j in ids]
                    self.assertEqual(extra, sum(map(len, sets)) - 4 * k)
                    p, q = rotations.loads(sets, k + max(1, int(plus)), int(cycle))
                    self.assertEqual(pay, p if int(plus) else q)
                    self.assertEqual(cost, extra + pay * int(fee))
            self.assertEqual(d["costs"]["wire/1/1/1"][0], 4)

    def test_all_windows(self):
        d = get("boxes")
        self.assertEqual(d["peak"], 1600)
        self.assertEqual(len(d["best"]), 7)
        old = prior("boxes")
        for t, v in zip(d["tours"], old["rotation"], strict=True):
            for (reset, cont), z in zip(t["corners"], v["corners"], strict=True):
                self.assertTrue(all(reset[k] == a for k, a in z[-1].items()))
            self.assertEqual(
                sum(b["windows"] - a["windows"] for a, b in t["corners"]),
                24 * t["tours"],
            )

    def test_cone_split(self):
        root = get("angles")["hold"]
        for k, t in root.items():
            self.assertEqual(len(t["graphs"]), 9)
            self.assertEqual(sum(t["labels"].values()), 9 * 2450)
            for _, p, q, x, y in t["graphs"]:
                self.assertEqual(len(set(x) ^ set(y)), 2)
        self.assertEqual(root["first"]["pairs"], [1050, 216, 443])
        self.assertEqual(root["second"]["pairs"], [467, 1092, 180])


class Pricing(unittest.TestCase):
    def test_histories(self):
        from composition.twentyfive.representations import LETTERS, full, batch, row

        d = get("representations")
        n, w, result = d["trials"][-1]
        self.assertEqual(sum(w), n)
        self.assertEqual(n + 128, 461)
        self.assertEqual([x[:2] for x in d["bounds"]], [[403200, 18], [403200, 5]])
        self.assertEqual(min(t[0] for t in d["menu"]), n)
        letters = [row(i) for i in range(256)] + [
            prior("common_order")["compact"]["extra"]
        ]
        for law, gap in [(2, 43318), (3, 1391)]:
            x, y, z, diff = result[f"{law}/1"]
            self.assertEqual(diff, gap)
            self.assertEqual(z[0] - x[0] - y[0], gap)
            self.assertEqual(result[f"{law}/0"][0], result[f"{law}/0"][1])
        self.assertEqual(
            full(letters, batch(letters), Counter(dict(zip(LETTERS, w)))), result
        )

    def test_literal_counts(self):
        from composition.twentyfive.variations import (
            candidates,
            mask,
            power,
            parameters,
        )

        d = get("variations")
        self.assertEqual([x["increment"] for x in d["certs"]], [360, 360])
        self.assertEqual(d["ordinary"], [1592, 1592])
        self.assertEqual(sum(d["exponents"].values()), 360)
        self.assertEqual(sum(n for e, n in d["exponents"].items() if int(e) <= 6), 303)
        for e, ps in d["powers"].items():
            self.assertEqual(ps, [16])
            a, _ = parameters(int(e))
            u, y = power(a, 16 * a, 16 * a * a)
            self.assertEqual((y, (u - 1) % (4 * a)), (0, 0))
        wanted = {tuple(t) for t in d["selected"] if t[1] > 1}
        for f in {t[0] for t in wanted}:
            for tag, v in candidates(f):
                self.assertEqual(mask(v), f | 64)
                wanted.discard(tuple(tag))
        self.assertFalse(wanted)

    def test_block_prices(self):
        q = get("compiler")
        self.assertEqual([v[:10] for v in q["records"]], prior("compiler")["records"])
        self.assertEqual(sum(v[9] > 32 for v in q["records"]), 192)
        self.assertEqual(max(min(v[9:]) for v in q["records"]), 22)
        self.assertEqual(len(q["hosts"]), 2952 // 12)
        for m, rate, bill, peak, idx, ties, low in q["ties"]:
            a = [(rate * t[6] + t[7], min(t[9:])) for t in q["records"] if t[0] == m]
            self.assertEqual(min(a), (bill, peak))
            self.assertEqual(a.count((bill, peak)), low)
            self.assertEqual(sum(x == bill for x, y in a), ties)
            self.assertEqual(bill, 575 if rate == 32 else 46)
        self.assertTrue(all(u[3] == 570 for u in prior("compiler")["controls"]))

    def test_steering(self):
        for v in get("steering").values():
            for menu in v.values():
                for kind, t in menu.items():
                    self.assertEqual(
                        sum(r[3] - r[5] for r in t["misses"]), t["counts"]["regret"]
                    )
                    self.assertEqual(
                        sum(r[1] - r[5] for r in t["misses"]),
                        t["counts"]["first_regret"],
                    )

    def test_warm_index(self):
        a, b = comparisons.Index(), comparisons.Index(False)
        for v in [
            {16: 4, 33: 2},
            {16: 3, 33: 2},
            {16: 3, 49: 2, 90: 5},
            {16: 3, 49: 2, 90: 5},
        ]:
            self.assertEqual(a.update(v), b.update(v))
        for r in get("comparisons")["records"]:
            self.assertEqual(r["index"][3:], r["counts"][:2])
            self.assertEqual(
                r["index"][1:],
                [r["full"][k] for k in ["states", "edges", "warm", "recompute"]],
            )

    def test_edit_policy(self):
        d = get("execution")
        for k, t in d["policies"].items():
            for s, z in zip(d["streams"], d["results"][k], strict=True):
                self.assertEqual(evaluate(s, t), z[:6])
                a, b = s["switches"]
                missed = [
                    (i, j)
                    for i, j in [(a, b), (b, 24)]
                    if not set(range(i, j)).intersection(t)
                ]
                self.assertEqual(z[6], len(missed))
                self.assertEqual(
                    z[7], sum(q[2] for i, j in missed for q in s["batches"][i:j])
                )
                self.assertEqual(
                    z[9], s["training"] * sum(i + 1 < j for i, j in zip(t, t[1:]))
                )
        self.assertEqual(d["policies"]["learn/1/1"], list(range(23)))

    def test_divisions(self):
        from composition.twentyfive.primes import score

        d = get("primes")
        old = prior("primes")
        self.assertEqual(
            sum(
                r["selected"][r["policy"][0]]["charged"][r["policy"][1]][0] for r in old
            ),
            226,
        )
        self.assertEqual(
            sum(r["selected"]["frozen"]["charged"][2][0] for r in old), 227
        )
        selected = control = best = 0
        for r in d["windows"]:
            menu = score(r)
            selected += menu[tuple(r["policy"])][0][2][0]
            control += menu["frozen", 2][0][2][0]
            best += max(z[0][2][0] for z in menu.values())
            for q, v in r["trials"]:
                self.assertEqual(menu[tuple(q)], v)
                for k, (_, _, partial, cost, slack) in zip([6, 7, 8], v[0]):
                    self.assertEqual(partial + cost + slack, r["limit"] * k // 8)
        self.assertEqual((selected, control, best), (206, 203, 210))


class Population(unittest.TestCase):
    def test_letters(self):
        self.assertEqual(len(PANELS), len(set(PANELS)))
        self.assertEqual(
            {p.name for p in ARCHIVE.glob("*.json")},
            {k + suffix + ".json" for k in PANELS for suffix in ("", "-seconds")},
        )
        self.assertTrue(all(get(k + "-seconds")["total"] > 0 for k in PANELS))

    def test_changes(self):
        d = get("ledger")
        self.assertEqual(d["new8"], 56 + len(d["transfers"]))
        self.assertEqual(d["open8"] + d["total8"], 2557)
        self.assertEqual(d["new9"], 1276 + 526 + 759 + 495)
        self.assertEqual(d["open9"], 5924695 - d["new9"])
        self.assertEqual(
            sum(map(len, d["sampled_open9"].values())), 3932 + 3264 - d["new9"]
        )
        for k, rows in get("revisit").items():
            old = {r[0]: r[2:4] for r in prior("revisit").get(k, []) if not r[1]}
            for m, fail, n, plants, t in rows:
                self.assertEqual(len(t), 1)
                self.assertNotEqual(t[0][:2], old.get(m))
                self.assertEqual(bool(fail), bool(t[0][2]))

    def test_ledger(self):
        from composition.twentyfive.ledger import run
        import json

        self.assertEqual(json.loads(json.dumps(run({}, ARCHIVE))), get("ledger"))
        for k, rows in get("outer").items():
            for m, n in Counter(t[0] for t in rows).items():
                self.assertEqual(n, 2)
                self.assertEqual(len({t[2] for t in rows if t[0] == m}), 2)
