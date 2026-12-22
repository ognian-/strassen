"""Campaign XXXVIII. Check certificates using only the archived public inputs."""

from itertools import combinations
from fractions import Fraction
import unittest

from composition.campaign38 import ARCHIVE, PANELS, render, run
from composition.thirtyeight.common import get


def data(name):
    return get(name, ARCHIVE)


class Campaign38(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertEqual(
                (ARCHIVE / (panel + ".json")).read_text(),
                render(data(panel)) + "\n",
                panel,
            )

    def test_delay_induction(self):
        # Independent check with exact geometric tail and integer floors
        # on each exponent. No search routine or floats in this proof.
        S = 10**15
        rows = data("delay")["rows"]
        self.assertEqual(min(t["rate"] for t in rows), 126384)
        self.assertLess(126384**624, 3**133 * 100000**624)
        for q in rows:
            rate = Fraction(100000, q["rate"])
            coeff = [-(-(S * rate ** (t + 1)) // 1) for t in range(1, 151)]
            tail = -(-(S * rate**152 / (1 - rate)) // 1)
            w = dict(q["weights"])
            h = w
            m = q["m"]
            self.assertEqual(min(w.values()), S)
            self.assertEqual(len(q["peaks"]), q["n"])
            for peak in q["peaks"]:
                self.assertEqual(max(h.values()), peak)
                new = {}
                for y in range(3 * m):
                    if y % 3 == 0:
                        continue
                    a = y
                    value = tail * peak
                    for c in coeff:
                        a = (2 * a) % (3 * m)
                        if a % 3 == 1 and a // 3 % 3:
                            value += c * h[a // 3]
                    new[y] = (value + S - 1) // S
                h = new
                m *= 3
            self.assertTrue(all(v <= w[y % q["m"]] for y, v in h.items()))

    def test_orders(self):
        from composition.thirtyeight.compiler import c, spill

        rows = data("compiler")
        self.assertEqual(len(rows), 144)
        self.assertEqual(sum(r[3] is not None for r in rows), 36)
        for (tag, cut, plan), (name, k, _, _) in zip(c.schedules(), rows, strict=True):
            path, start, log = rows[k][3]
            program, _ = c.replay(plan, path)
            cost, (_, _, first, events) = spill(program, 15, True, (-1, -1))
            self.assertEqual(cost, 2)
            self.assertEqual(render([first, events]), render([start, log]))
            self.assertLessEqual(max(len(t[-1]) for t in events), 15)

    def test_readers(self):
        from composition.thirtyseven.readers import packs

        plan = data("readers")["plan"]
        self.assertEqual(len(plan), 80)
        owners = [
            (k, set(v[:-1])) for k, (_, g) in enumerate(packs()["packs"]) for _, v in g
        ]
        seen = set()
        for i, (x, ids, tests) in enumerate(plan):
            current = {j for j, (k, g) in enumerate(owners) if x in g} - seen
            self.assertEqual(set(ids), current)
            seen.update(ids)
            self.assertLessEqual(i + 1 + len(tests), 80)
            self.assertEqual(len(ids) - 1, len(tests))
            for u, y in zip(ids, tests):
                self.assertEqual([j for j, (_, g) in enumerate(owners) if y in g], [u])
        self.assertEqual({k for j, (k, g) in enumerate(owners) if j not in seen}, {0})
        self.assertEqual(sum(len(ids) == 3 for x, ids, t in plan), 21)
        self.assertFalse(data("reader_bound")["cheaper"])

    def test_replays(self):
        for name in ("fold", "faces", "chiral", "wires", "links", "dispatch"):
            self.assertEqual(render(run(name, {})), render(data(name)), name)

    def test_wires(self):
        from composition.thirtyeight.wires import centres

        # The two coordinate axes have a common centre.
        self.assertEqual(
            list(centres({(0, 1): 1, (0, -1): 1, (1, 0): 1, (-1, 0): 1})),
            [((1, 0, 0), [2, 2])],
        )
        for kind, n, k in [(0, 1176, 514), (1, 720, 228)]:
            rows = [r for A, R in data("wires") for r in R if r[0] == kind]
            self.assertEqual((len(rows), sum(r[3] for r in rows)), (n, k))
            self.assertFalse(any(r[4] for r in rows))

    def test_harmonics(self):
        from composition.thirtythree.disclosure import signals

        t = data("harmonics")
        self.assertEqual(len(t["supports"]), 61)
        self.assertEqual(sum(len(v) for _, _, v in t["supports"]), 116)

        def verify(g, *_):
            for E in t["cuts"]:
                nodes = {i for e in E for i in e}
                self.assertEqual(len(nodes), 14)
                self.assertEqual(
                    set(map(tuple, E)), set(combinations(sorted(nodes), 2))
                )
            for bits, n, rows in t["supports"]:
                for a, b, terms, proofs in rows:
                    self.assertEqual(sum(len(v) == 2 for v in terms), 2)
                    self.assertEqual(bits, sorted({i for v in terms for i in v}))
                    part = {
                        x
                        for x, i, j in g
                        if sum(all(x >> k & 1 for k in m) for m in terms) % 2
                    }
                    for side, (w, _, colors) in enumerate(proofs):
                        self.assertLessEqual(w, 13)
                        C = dict(colors)
                        for x, i, j in g:
                            if (x in part) == (not side):
                                self.assertNotEqual(C[i], C[j])

        signals(verify)
        for k in range(2):
            self.assertEqual(
                min(t[k][0] for b, c, R in t["supports"] for t in R), 74070
            )

    def test_books(self):
        for q, common, cap, _, total, (adaptive, static), base, G, _ in data("codes"):
            self.assertEqual((cap, len(G), static[0]), (15, 8, total))
            self.assertEqual(total, 121 if q == 2 else 120)
            for (_, w), (_, v) in combinations(G, 2):
                self.assertGreaterEqual(sum(a != b for a, b in zip(w, v)), 4)
            self.assertEqual(base, sum(x for x, w in G))
            d, dates, *_ = adaptive
            groups = dict(
                zip(sorted({tuple(w[: d + 1]) for _, w in G}), dates, strict=True)
            )
            bins = {}
            for cost, w in G:
                self.assertEqual(
                    cost, sum(1 + a + abs(a - b) for a, b in zip(w, [0] + w)) + w[-1]
                )
                for j in (d, groups[tuple(w[: d + 1])]):
                    bins.setdefault((j, w[j]), set()).add(tuple(w[:j]))
            self.assertEqual(
                total, base + sum((len(s) + 1) // 2 for s in bins.values())
            )

    def test_spacing(self):
        from composition.thirtyeight.spacing import solution

        for n, h in [(29, 16), (41, 23)]:
            bounds = []
            for j, k, B, cases in data("spacing"):
                if j != n:
                    continue
                for m, r in enumerate(cases):
                    if r is None:
                        size = n // 2 + (m == 2)
                        self.assertGreater(size * (size + 1) // 2, 2 * B)
                        continue
                    ratio, g, cut, interval, actual = r
                    self.assertEqual(solution(n, k, m), (Fraction(ratio), g, cut))
                    self.assertGreater(sum(cut), 2 * B)
                    self.assertLessEqual(sum(g), 2 * B)
                    lo, hi = map(Fraction, interval[1:-1].split(","))
                    if k == h and not m:
                        self.assertEqual(actual[-3], interval)
                        winner = hi
                    else:
                        bounds.append(lo)
            self.assertLess(winner, min(bounds))

    def test_marks(self):
        from composition.thirtyeight.marks import m

        _, games = m.m.prepare()
        for life, height, resets, fee, rent, cost, w in data("marks"):
            if height == 3:
                self.assertEqual(cost, -1)
                continue
            self.assertEqual(cost, 20 - life)
            self.assertTrue(all(x // 4 & (games[14][0][1] >> 1) for x in w if x > 0))
            self.assertEqual(
                cost, m.replay(games[14], 4, fee, w, 2, rent, life + 1, resets)[0]
            )
            with self.assertRaises(AssertionError):
                m.replay(games[14], 4, fee, w, 2, rent, life + 1, 2)

    def test_fox(self):
        from composition.thirtyeight.fox import covers

        a = data("fox")
        menu, cuts, _ = covers()
        self.assertEqual(render(list(cuts.items())), render(a["cuts"]))
        self.assertEqual(len(menu), 36)
        for c in cuts:
            for t in ["triple", "purchase"]:
                self.assertGreaterEqual(len(set(c) & set(a[t])), 3)
        for row, cert in zip(a["checks"], data("rays"), strict=True):
            self.assertEqual(row[:2], cert[:2])
            self.assertEqual(len(row[-1][1]), row[4])
            self.assertEqual(len(row[-1][-1]), sum(cert[2].values()))
            self.assertFalse(cert[-1])
        self.assertEqual(render(run("rays", {})), render(data("rays")))

    def test_joint(self):
        t = data("chiral")
        self.assertEqual(t["binary"], t["free"])
        for e, f, curve in t["binary"]:
            for (_, a, b), (x, c, d) in zip(curve, curve[1:]):
                self.assertEqual(a + Fraction(x) * b, c + Fraction(x) * d)
            self.assertEqual(curve[-1][1:], [25 * e + 17 + 9 * f, 0])
        self.assertEqual(len(data("witness")), 407)
        for _, _, _, front, keep in data("witness"):
            for cap, start, h, left, right, a, b, plan in keep:
                for z, inc in [(start, left), (h, right)]:
                    wins = all(
                        2 * a + Fraction(z) * b < 2 * c + Fraction(z) * d
                        for k, _, _, c, d, _ in front
                        if k < cap
                    )
                    self.assertEqual(wins, inc)

    def test_rotations(self):
        from composition.thirtyeight.rotations import r

        improved = 0
        for (j, records), f, g in zip(
            data("rotations"),
            r.get("rotations", r.XXIII),
            r.get("rotations"),
            strict=True,
        ):
            paths, _ = r.menu(f, g)
            for ids, counts, pair in records:
                if all(pair) and pair[1][0] < pair[0][0]:
                    improved += 1
                for offer in filter(None, pair):
                    peak, warm, load, recipe, cold, log, seed = offer
                    sets, tags = zip(*(r.keys(paths[i]) for i in ids))
                    cache = [s | set(recipe[0]) for s in sets]
                    if len(recipe) > 1:
                        _, x, y, a, b = recipe
                        for i in range(a, b):
                            cache[i] = sets[i] | (set(recipe[0]) - {x}) | {y}
                    hard = tuple(range(4))
                    self.assertEqual(max(map(len, cache)), peak)
                    self.assertEqual(
                        sum(len(s - cache[i - 1]) for i, s in enumerate(cache)), load
                    )
                    self.assertEqual(r.test(tags, cache, hard), (cold, log))
                    _, _, h = r.test(tags, cache, hard, None, {})
                    self.assertEqual(sorted(h), seed)
                    miss, _, after = r.test(tags, cache, hard, None, h)
                    self.assertEqual(after, h)
                    self.assertEqual(miss + load, warm)
                    self.assertLessEqual(warm, 10)
        self.assertEqual(improved, 40)

    def test_profiles(self):
        self.assertEqual(render(run("tariffs", {})), render(data("tariffs")))
        for row in data("walsh"):
            self.assertEqual(len(row["goals"]), len(set(map(tuple, row["goals"]))))
            union = 0
            for deps, dates, keys in row["patterns"]:
                union |= dates
                for key in keys:
                    for mask in deps[2:]:
                        a, b = abs((key & 63) - 24), abs(((key >> 6) & 63) - 24)
                        self.assertEqual(mask, 1 << a | 1 << b)
                        key >>= 12
                    self.assertFalse(key)
            self.assertEqual(union, (1 << len(row["goals"])) - 1)
        self.assertEqual(data("links")["common"], 39324)
        self.assertFalse(
            any(t["unresolved"] or t["counts"] for t in data("jones")["results"])
        )
        for i, (k, j, w, z, path) in enumerate(data("smooth")["traces"], 1):
            self.assertEqual(len(path), i)
        self.assertEqual(len(data("smooth")["traces"]), 4)
        self.assertEqual(len(data("angles")), 14)

    def test_clock_buckets(self):
        q = data("cohorts")
        table = {(i, j): (u, v) for i, j, u, v in q["intervals"]}
        self.assertEqual(table[41, 42], (213, 62))

        def bits(n):
            return (n - 1).bit_length()

        for fee, (best, paths) in enumerate(q["costs"]):
            self.assertEqual(best, min(paths))
            for cost, k, path in paths:
                self.assertEqual((len(path), path[-1]), (k, q["dates"]))
                self.assertEqual(
                    cost,
                    bits(k)
                    + max(
                        sum(map(bits, table[i, j])) + fee * bits(j - i)
                        for i, j in zip([0] + path, path)
                    ),
                )
