"""Campaign XXXVI. Check certificates using only the archived public inputs."""

from itertools import combinations
from fractions import Fraction
import unittest

from composition.campaign36 import ARCHIVE, PANELS, render, run
from composition.thirtysix.common import get, past


def data(name):
    return get(name, ARCHIVE)


class Campaign36(unittest.TestCase):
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
        self.assertEqual(min(t["rate"] for t in rows), 126391)
        self.assertLess(126391**1956, 3**417 * 100000**1956)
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

    def test_global_triangle(self):
        from composition.thirtyfive.digits import system, check, extend

        a, b = [t["separate"][0] for t in past(30, "digits")]
        common = sorted(set(a) & set(b))
        self.assertEqual(len(common), 429)
        tables = past(34, "digits")
        self.assertEqual([j for j, _ in data("digits")], list(range(360, 400, 2)))
        for j, (shared, left, right) in data("digits"):
            g = tables[0]["rows"][j][0]
            m, n, R = system(common, g)
            v = set(shared[1])
            self.assertTrue(v <= set(range(n)))
            self.assertLessEqual(len(v & set(range(m))), 84)
            for s, x, y in R:
                self.assertGreaterEqual(
                    sum(i in v for i in x) - sum(i in v for i in y), s
                )
            for t, clauses, (flag, cuts, proof) in zip(
                tables, [a, b], [left, right], strict=True
            ):
                self.assertEqual(flag, "verified")
                self.assertEqual(t["rows"][j][:2], [g, False])
                check(extend(system(clauses, g), cuts), proof, 84)
                if j == 362:
                    self.assertEqual(t["rows"][j][2][2][:2], [19, 85])

    def test_cubic(self):
        r = data("jets")
        for size, width, T in r["choices"]:
            self.assertEqual(len(T), size)
            self.assertEqual(
                len({j for m in T for j in range(10) if m >> j & 1}), width
            )
            for x, y in past(34, "optics")["jets"]:
                self.assertEqual(sum((x & t == t) ^ (y & t == t) for t in T) % 2, 1)
        self.assertEqual(r["choices"][0][:2], [14, 6])
        self.assertEqual(render(run("jets", {})), render(r))

    def test_harmonic(self):
        from composition.thirtythree.disclosure import signals

        t = data("harmonics")
        self.assertEqual(sum(len(x) == 2 for x in t["terms"]), 2)

        def verify(g, *_):
            part = {
                x
                for x, a, b in g
                if sum(all(x >> j & 1 for j in m) for m in t["terms"]) % 2
            }
            self.assertEqual(sorted(part), t["answers"])
            for E in t["restrictions"]:
                nodes = {i for e in E for i in e}
                self.assertEqual(len(nodes), 14)
                self.assertEqual(
                    set(map(tuple, E)), set(combinations(sorted(nodes), 2))
                )
            for side, (n, _, colors) in enumerate(t["proof"]):
                self.assertLessEqual(n, 13)
                C = dict(colors)
                self.assertTrue(set(C.values()) <= set(range(n)))
                for x, a, b in g:
                    if (x in part) == (not side):
                        self.assertNotEqual(C[a], C[b])

        signals(verify)

    def test_codes(self):
        for q, k, cap, _, fee, G, _ in data("codes"):
            self.assertEqual((len(G), cap, fee), (8, 15, 116 if q == 2 else 114))
            for cost, w in G:
                self.assertEqual(
                    cost, sum(1 + a + abs(a - b) for a, b in zip(w, [0] + w)) + w[-1]
                )
            for (_, w), (_, v) in combinations(G, 2):
                self.assertGreaterEqual(sum(a != b for a, b in zip(w, v)), 4)
        self.assertEqual(render(run("checkpoints", {})), render(data("checkpoints")))

    def test_replays(self):
        for name in [
            "recovery",
            "quotes",
            "knots",
            "paths",
            "faces",
            "smooth",
            "ranks",
            "optics",
            "rival",
        ]:
            with self.subTest(name=name):
                self.assertEqual(render(run(name, {})), render(data(name)))

    def test_signed_completion(self):
        from composition.thirtysix.compiler import c, spill, live

        ids = set()
        for (tag, cut, plan), (t, i, (n, path, first, log)) in zip(
            c.schedules(), data("compiler"), strict=True
        ):
            self.assertEqual(list(tag), t)
            ids.add(i)
            p, _ = c.replay(plan, path)
            self.assertEqual(live(p), 17)
            self.assertEqual(n, 1)
            bill, (_, _, v, events) = spill(p, 16, True, (-1, -1))
            self.assertEqual((bill, v), (n, first))
            self.assertTrue(all(len(e[-1]) <= 16 for e in events))
        self.assertEqual(len(ids), 4)

    def test_arrival_certificate(self):
        self.assertEqual(render(run("certificate", {})), render(data("certificate")))
        for r in data("certificate"):
            self.assertEqual(len(r["edges"]), 90)
            self.assertEqual(r["clash"], [16, 415, 510])
        for r in data("fractional"):
            x, y = [list(map(Fraction, r[k])) for k in ("lower", "upper")]
            self.assertTrue(min(x + y) >= 0)
            self.assertEqual(sum(x), 4)
            self.assertEqual(sum(y), 4)
            for G in r["classes"]:
                self.assertLessEqual(sum(x[j] for j in G), 1)
            for j in range(len(x)):
                self.assertGreaterEqual(
                    sum(t for t, G in zip(y, r["classes"]) if j in G), 1
                )

    def test_exchange(self):
        from composition.thirtythree.routes import earlier, e

        base = {tuple(t["case"]): t["base"] for t in earlier("exchange")["rows"]}
        for (tag, k, b, stages), limit in zip(
            data("exchange"), [16, 28, 16, 2, 9, 2], strict=True
        ):
            for depth, _, _, ok, *extra in stages:
                self.assertEqual(depth <= limit, bool(ok))
                if not ok:
                    self.assertTrue(extra[-1])
                    *costs, u, v = extra[-1]
                else:
                    u, v = ok
                    costs = b
                self.assertEqual(costs, [max(u[0], v[0]), u[0] + v[0], u[1] + v[1]])
                self.assertEqual(u[-1][: depth + 1], v[-1][: depth + 1])
                self.assertTrue(
                    any(
                        cut >> u[2][1] & 1
                        and not cut >> v[2][1] & 1
                        and all((cut & h).bit_count() == 1 for h in (12, 18, 33))
                        for cut in range(1, 64)
                    )
                )
                for charge, n, case, path in (u, v):
                    self.assertEqual(n, len(path) - 1)
                    self.assertIn(case[-1], path)
                    g = e.graph(tuple(case))
                    self.assertEqual(g["root"], path[0])
                    self.assertEqual(g["root"], path[-1])
                    self.assertEqual(
                        e.travel(tuple(case), path)[k], charge + base[tuple(case)][k]
                    )
                    self.assertTrue(
                        e.old.selections(
                            e.old.reading(tag, e.old.spelling(g, path, case[2]))
                        )[0]
                    )

    def test_prices(self):
        from collections import Counter

        self.assertEqual([len(x[-1]) for x in data("rays")], [0] * 3)
        self.assertEqual(sum(t[1] for _, _, g in data("clocks") for t in g), 2190418)
        self.assertEqual(
            sum(
                Fraction(t[3][0]) < Fraction(t[2][0])
                for _, _, g in data("clocks")
                for t in g
            ),
            90,
        )
        self.assertEqual(
            [max(v for v, n in h) for h in data("optics")["erasure"]],
            [42 + 9 * f for f in range(7)],
        )
        self.assertEqual(
            Counter(t["bound"] for i, k, t in data("packing")),
            {1: 14, 10: 4, 6: 2, 8: 2, 4: 2},
        )
        for _, g in data("eml"):
            for i, j, (_, _, (switches, writes, peak, versions, path)) in g:
                a = b = c = d = 0
                prev = {}
                for mask, z, ids in path:
                    self.assertEqual(mask.bit_count(), 15)
                    a += int(bool(b) and mask != b)
                    c += (mask & ~b).bit_count()
                    b = mask
                    now = dict(
                        zip(
                            (i for i in range(mask.bit_length()) if mask >> i & 1),
                            ids,
                            strict=True,
                        )
                    )
                    d += sum(prev.get(i) != v for i, v in now.items())
                    prev = now
                    self.assertLessEqual(z, peak)
                self.assertEqual((a, c, d), (switches, writes, versions))
                self.assertEqual((a, c), (2, 17))
        for (_, _, _, _, _, A), (_, _, _, B) in zip(
            data("marks"), past(34, "marks"), strict=True
        ):
            self.assertTrue(all(a[0] == b[0] + 1 for a, b in zip(A, B, strict=True)))

    def test_scope_and_controls(self):
        self.assertEqual(len(data("jones")["results"]), 6)
        self.assertTrue(
            all(
                not r["unresolved"] and not r["counts"]
                for r in data("jones")["results"]
            )
        )
        self.assertEqual(data("ninth")["coverage"]["open"], 5888878)
        self.assertEqual(min(t[-1][0] for t in data("dispatch")), 1020)
        self.assertEqual(data("smooth")["control"]["equal_changed"], 41)
        self.assertEqual(data("readers")["sizes"], [83, 80, 61])
        self.assertEqual(data("contact")["arithmetic"]["matched"], 950)
        self.assertEqual(data("founders")["pins"], get("founders")["pins"])
        self.assertEqual(
            [v[:2] for v in data("transport")["joint"]["front"]],
            [[46, 291], [47, 289], [48, 284], [49, 269], [50, 268]],
        )
        self.assertEqual(
            [v[0] for v in data("variations")["front"]], list(range(33664, 33680))
        )

    def test_dispatch_winners(self):
        from composition.thirtyfour.fold import triple, replay

        rows = {r[1]: r for r in past(32, "fold")["literal"]}
        for tags, initial, count, (price, y, pair, bits, slots) in data("dispatch"):
            x, _, n, g, h, _ = rows[y]
            u = [q[:] for q in g]
            v = [q[:] for q in h]
            for t in pair:
                u.append(u[t][1:])
                u[t] = u[t][:1]
            for i, (a, b) in enumerate(slots):
                if bits >> i & 1:
                    v[a][b] = n + pair.index(v[a][b])
            v.extend(v[t][:] for t in pair)
            replay(x, y, u, v)
            arms = [[x, y, n + 2, u, v, None] if t == y else rows[t] for t in tags]
            r, cl, go = triple(arms)
            self.assertEqual(r, price)
            for x, j, m, G, H, _ in arms:
                for i, row in enumerate(H):
                    self.assertEqual(go[cl[j, i]], [cl[j, t] for t in row])

    def test_successor_languages(self):
        results = data("smooth")["results"]
        self.assertEqual(len(results), 41)
        for key, z, root, succ in results:
            for pair in [root, *[r for _, r in succ]]:
                for trace, edges, states in pair:
                    self.assertFalse(trace)
            self.assertEqual(len(root), 2)
        for tag, U, blocks in data("union"):
            self.assertEqual([tag, U, len(blocks)], [6900, 97, 16])
            for _, trials in blocks:
                self.assertEqual(len(trials), 108)
                self.assertFalse(any(answer for config, answer in trials))

    def test_frame_inequalities(self):
        from fractions import Fraction as F

        a, b, *cuts = data("pascal")["designs"]
        for (n, item), (m, seq, need, budget, edges) in zip([a, b], cuts, strict=True):
            self.assertEqual(n, m)
            self.assertTrue(sum(seq) == need > budget == 2 * (n - 1) ** 2)
            self.assertEqual(len(seq), n // 2)
            self.assertEqual(seq[0], 1)
            failures = {(u, v): list(map(F, p)) for u, v, p, _, _ in edges}
            for x, y in zip(seq, seq[1:]):
                self.assertGreater(y, x)
                if y == x + 1:
                    continue
                v = y - 1
                self.assertEqual(
                    failures[x, v], [F(-v - 2, 200 * (v - x)), F(-x - 2, 200 * (v - x))]
                )

    def test_order_and_budget(self):
        a = data("ordering")
        self.assertEqual(render(run("ordering", {})), render(a))
        self.assertEqual(sum(r[-2] for r in a["packing"]), 10)
        self.assertEqual(
            [t[1][-1] for t in data("founders")["ties"]], [89, 70, 71, 92, 92, 92]
        )
        self.assertEqual([s[3][0] for s in data("search")["depots"]], [89, 549])
        for _, h, _, base, _, joint, triple in data("search")["depots"]:
            self.assertEqual(h, {"0": 1, "1": 1})
            self.assertEqual(base[:2], joint[:2])
            self.assertIsNone(triple)
        self.assertEqual(render(run("links", {})), render(data("links")))
