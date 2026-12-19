"""Rejoin the XIX panels and replay small instances independently."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb
from random import Random
from unittest import TestCase

from composition.campaign18 import ARCHIVE as XVIII
from composition.campaign19 import ARCHIVE, PANELS, render
from composition.eight.matrix import encode
from composition.nineteen import (
    chiral,
    comparisons,
    compiler,
    fox,
    matrix,
    rdic,
    rotations,
    transport,
    trees,
    union,
    variations,
    walsh,
    wires,
)
from composition.seventeen import digits


def read(name, path=ARCHIVE):
    return json.loads((path / (name + ".json")).read_text())


def rank(values):
    piv = {}
    for x in values:
        while x and x.bit_length() in piv:
            x ^= piv[x.bit_length()]
        if x:
            piv[x.bit_length()] = x
    return len(piv)


class Panels(TestCase):
    def test_records(self):
        for k in PANELS:
            self.assertEqual(json.loads(render(read(k))), read(k))
            self.assertGreater(read(k + "-seconds")["total"], 0)

    def test_alphabet(self):
        letters = compiler.alphabet(4)
        self.assertEqual(len(set(letters)), (3**4 - 1) // 2 - 4)
        rng = Random(1905)
        for i in range(14):
            rows = tuple(rng.sample(letters, 6))
            before = compiler.overlap.solve(rows, extra=letters)
            self.assertEqual(compiler.price(rows)["reversed"], before["reversed"])
        result = read("compiler")
        self.assertFalse(result["core"]["gains"])
        for field in ("curves", "counts", "changes"):
            self.assertEqual(result[field], read("compiler", XVIII)[field])

    def test_glue(self):
        b = transport.b
        data = read("transport", b.TEN)
        options = read("transport", b.ARCHIVE)
        for k, r in read("transport").items():
            if not r["graphs"]:
                continue
            _, spaces, h = b.data(data[k])
            self.assertEqual(Counter(len(i) for i, _, a in r["graphs"]), {8: 4194, 9: 3051})
            self.assertEqual(sum(len(a) for i, m, a in r["graphs"]), r["sections"])
            self.assertTrue(all(v[0] >= 0 for i, m, a in r["graphs"] for v in a))
            for n, success in product((8, 9), (0, 1)):
                ids, m, (seed, *indices) = next(
                    (i, m, v)
                    for i, m, a in r["graphs"]
                    for v in a
                    if len(i) == n and bool(v[0]) == success
                )
                edges = {
                    (ids.index(i), ids.index(j)): h[i, j]
                    for z, (i, j) in enumerate(h)
                    if m >> z & 1
                }
                section = [options[k]["options"][i][j] for i, j in zip(ids, indices, strict=True)]
                ans = b.glue(
                    [spaces[i] for i in ids], edges, data[k]["reading"], section, seed or 99
                )
                self.assertIsNotNone(ans)
                self.assertEqual(bool(ans), success)

    def test_binary(self):
        census = read("population")
        panel = read("matrix")
        totals = Counter()
        for k, h in matrix.variants():
            terms = [list(map(int, x.split())) for x in encode(h).splitlines()]
            self.assertEqual(sum(z["count"] for z in census[k].values()), comb(23, 15))
            tags = {}
            for tag, b in census[k].items():
                totals["rejected"] += b["rejected"]
                self.assertEqual(len(set(b["sample"])), min(64, b["count"] - b["rejected"]))
                for m in b["sample"]:
                    self.assertEqual(m.bit_count(), 15)
                    r = sorted(
                        rank(v for i, v in enumerate(col) if m >> i & 1) for col in zip(*terms)
                    )
                    self.assertEqual(tag, "".join(map(str, r)))
                    tags[m] = tag
            self.assertEqual(list(tags), [a[0] for a in panel[k]])
            for m, why, n, lo, hi, tried, filtered, plant, *_ in panel[k]:
                self.assertLessEqual(max(n, plant), 24)
                self.assertLessEqual(filtered, tried)
                totals[why] += 1
                if tags[m][-1] == "8":
                    self.assertEqual(why, 0)
        self.assertEqual(totals, {"rejected": 432668, 0: 3733, 2: 1114, 6: 38, 8: 14})

    def test_mixed(self):
        r = read("walsh")
        first, second = walsh.replay(walsh.x.library())
        self.assertEqual([x["price"] for x in (first, second)], [56, 59])
        self.assertEqual([min(28, x) for x, n in r["scores"]], [27, 28, 25, 28, 28, 25, 28, 26, 27])

    def test_codec(self):
        # Exhaust every admissible complement class, independent of the DP.
        for x, y in [(0, 255), (3211, 3211 ^ 0x550F), (12345, 12345 ^ 0x0FF0)]:
            values = [z for z in range(32768) if (x ^ z).bit_count() == (y ^ z).bit_count() == 8]
            self.assertEqual(len(values), 2450)
            for z in values:
                msg = trees.encode(x, y, z)
                self.assertLess(msg, 8192)
                self.assertEqual(trees.decode(x, y, msg), z)

    def test_winners(self):
        data = read("trees")["records"]
        for (h, x, y, t), r in zip(trees.cases(), data, strict=True):
            self.assertEqual([h, x, y], [r["shape"], r["first"], r["second"]])
            self.assertEqual(r["shared"], 0)
            trees.verify(t, (x, y, r["third"]), r["edges"])
        self.assertEqual(sum(r["pairs"] for r in data[8:]), 75937)

    def test_interval(self):
        a = read("rotations")
        self.assertEqual(rotations.sidon(), a["probes"])
        for i, j, k, h in combinations(range(17), 4):
            q = (1 << j) - (1 << i) + (1 << h) - (1 << k)
            self.assertTrue(any((p & q).bit_count() % 2 for p in a["probes"]))
        for row in a["curve"]:
            silent = [n for u, n in a["edges"][112:] if not u & row["mask"]]
            self.assertEqual(
                (row["test"]["missed"], row["test"]["skipped"]), (sum(silent), 2450 * len(silent))
            )

    def test_streams(self):
        r = read("execution")
        self.assertEqual(r["score"], sum(x["prices"][r["chosen"] - 1] for x in r["streams"]))
        self.assertEqual(r["chosen"], min(r["history"], key=lambda v: v[-1])[0])
        for a, b in zip(read("primes")[::2], read("primes")[1::2]):
            self.assertEqual(
                a["selected"]["frozen"]["constants"], b["selected"]["frozen"]["constants"]
            )
            for p in (a, b):
                self.assertTrue(all(x["hits"] <= p["oracle"] for x in p["selected"].values()))


class Arithmetic(TestCase):
    def test_digit_flags(self):
        res = read("digits")
        self.assertEqual(
            res["distinct_class_weight"] + res["repeated_class_weight"], comb(res["limit"] - 1, 4)
        )
        for loops, f in digits.controls():

            def arrival(extras):
                rows = [x for b in (*digits.u.BASES, *extras) for x in digits.u.observe(loops, b)]
                for i, vs in enumerate(digits.u.flags(digits.u.reduce_flags(rows)), 1):
                    if rank(vs) == rank([*vs, f]):
                        return i
                return 4

            for i, j, n, *bs in res["transitions"]:
                if i != j:
                    self.assertEqual(arrival(bs), j)
                    self.assertEqual(min(map(arrival, combinations(bs, 3))), i)

    def test_deletions(self):
        r = read("rdic")
        for a, b in zip(r["records"][::2], r["records"][1::2]):
            self.assertEqual(a["counts"], b["counts"])
            c = a["counts"]
            for field in ("deletion", "baseline"):
                self.assertEqual(
                    c[field],
                    sum(c.get(field + "_" + v, 0) for v in ("lost", "literal", "separate")),
                )
        self.assertEqual(json.loads(render(rdic.run({}, ARCHIVE))), r)

    def test_union(self):
        r = read("union")
        self.assertEqual(r["separate"], read("union", XVIII)["requested"])
        self.assertEqual(json.loads(render(union.run({}, ARCHIVE))), r)
        self.assertLess(r["deletion"]["before"], r["deletion"]["after"])

    def test_cells(self):
        panel = read("wires")
        self.assertEqual(sum(n for k, n in panel["records"]), comb(45, 10))
        t = panel["example"]
        cells = t["cells"]
        for k, v in wires.w.layer_data([(*q, 1) for q in t["params"]]).items():
            size, budget, e = cells["".join(map(str, k[-2:]))]
            self.assertEqual([size, budget], wires.count(v, t["b"])[:2])
            self.assertEqual(e, size - 2 * budget)

        def price(keys):
            a, b, _ = map(sum, zip(*(cells[k] for k in keys)))
            return (a + b - 1) // b

        self.assertEqual(
            [
                price(keys)
                for keys in (["00"], ["00", "01"], ["00", "10"], cells, ["00", "01", "10"])
            ],
            [2, 2, 2, 2, 3],
        )

    def test_six_modes(self):
        r = read("fox")
        t, rad, rows, ranks = fox.clock_rows(6)
        self.assertEqual(ranks, r["ranks"])
        # Form sum bins from four disjoint pieces of the ordered product.
        # Decompose each radical directly before taking the moments.
        u = [0, 3, 5, 1, 0, 9, 7]
        v = [0, 2, 0, 4, 9, 1, 2]
        bins = Counter()
        for a, b in product((range(1, 3), range(3, 7)), (range(1, 5), range(5, 7))):
            for i, j in product(a, b):
                for n, sign in ((i, 1), (j, 1), (i + j, -1)):
                    d = max(x for x in range(1, 4) if n % (x * x) == 0)
                    bins[i + j, n // (d * d)] += sign * u[i] * v[j] * d
        weights = [u[i] * v[j] + (i != j) * u[j] * v[i] for i, j in t]
        for row_id, row in enumerate(rows):
            power, index = divmod(row_id, len(rad))
            self.assertEqual(
                sum(a * b for a, b in zip(row, weights, strict=True)),
                sum(s**power * bins[s, rad[index]] for s in range(2, 13)),
            )
        self.assertEqual(fox.rank(r["cubics"]), 10)
        self.assertEqual(r["pencils"], comb(r["fixed_factors"], 2))
        p = r["positive"]
        y = list(map(Fraction, p["centre"]))
        val, jac = fox.equations(y, t, rows[: 2 * len(rad)])
        self.assertLess(max(map(abs, val)), Fraction(1, 10**33))
        self.assertEqual(fox.rank([[v[k] for k in p["columns"]] for v in jac]), 13)
        self.assertGreater(min(y), Fraction(p["radius"]))
        self.assertGreater(y[12] * y[18] - y[0] * y[6], Fraction(164, 100))


class Comparisons(TestCase):
    def test_dense_and_sparse(self):
        m = 5
        for adj, dense in product((False, True), repeat=2):
            state = comparisons.Support(m, adj)
            records = []
            for f in range(1, 32) if dense else [3]:
                for i in range(m):
                    if f >> i & 1:
                        records.append((f, 1 << i, 1 + i))
                        state.update([(1 << i, [0])], f, [1 + i], 1)
            packet = state.send()
            self.assertEqual(packet[1] is None, dense)
            got = comparisons.restore(m, adj, packet)
            totals = [
                (sum(c for f, u, c in records if next(1 << j for j in p if f >> j & 1) & u), p)
                for p in permutations(range(m))
            ]
            price, p = min(totals)
            self.assertEqual(
                got, dict(cost=price, order=list(p), ties=sum(v == price for v, _ in totals))
            )
            for f, u, c in records:
                state.update([(u, [0])], f, [c], -1)
            self.assertEqual((state.base, len(state.values)), (0, 0))

    def test_old_quotient(self):
        old = read("variations", XVIII)
        self.assertEqual(sum(map(int, old["letters"])), variations.PRIVATE)
        masks = [f for f in range(16384) if f & 1048]
        self.assertEqual(
            sum((f & variations.PRIVATE).bit_count() for f in masks),
            old["results"]["calibrated"]["nonzero"],
        )
        self.assertEqual(sum(f.bit_count() - 1 for f in masks), read("variations")["lower"])

    def test_new_failures(self):
        more = list(variations.boundary())
        self.assertEqual(sorted(f for f, q in more), read("variations")["beyond"]["boundary"])
        for f in range(16384):
            if f & 1048 == 0 and f & 4128 == 4128:
                more.append((f, variations.large(f, 5)))
        self.assertEqual(len(set(f for f, q in more)), 576)
        for f, q in more:
            self.assertFalse(f & 1048)
            self.assertEqual(
                f, sum(1 << i for i, v in enumerate(variations.j.p.constraints(q)) if v)
            )

    def test_brackets(self):
        r = read("chiral")
        self.assertEqual(chiral.control(), r["interchange"])
        for n in range(2, 6):
            seen = {
                chiral.symbol(t, w)
                for w in product(range(4), repeat=n)
                for t in chiral.ch.planar(0, n)
            }
            self.assertEqual(len(seen), r["statistics"][n - 2]["symbols"])
