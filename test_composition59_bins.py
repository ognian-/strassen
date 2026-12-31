"""Independent arithmetic and information checks on the physical bins."""

import json
from itertools import combinations, product
from math import comb, gcd
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine._binpeak import relation
from composition.fiftynine._binprices import Instrument
from composition.fiftynine._binsecond import prices
from composition.fiftynine.fourteen import pairs


def read(key):
    return json.loads((ARCHIVE / (key + ".json")).read_text())


class TestPrices(TestCase):
    def test_selected_inverse(self):
        # At 132, independently reconstruct the entire integer table at the
        # cheapest peak. Start at the physical identity and minimize every
        # nonconstant coordinate on its own by nearest integer division.
        B = Instrument(6)
        P = read("binprices")[0]
        i = P["best"][0]
        K, _, V, _, _ = relation(B, i)
        self.assertEqual(gcd(*K), 1)
        A = B.U[B.physical].astype(object)
        self.assertEqual(list(K @ A), [0] * B.n)
        self.assertEqual(list(V @ A), [0] * B.n)
        total = peak = count = 0
        for j in range(B.n):
            y = B.row(j)
            x = [a - y[i] * v for a, v in zip(y, V, strict=True)]
            self.assertEqual(x[i], 0)
            choices = {
                rounding(a, k) for a, k in zip(x, K, strict=True) if k and (2 * a) % k
            }
            self.assertEqual(len(choices), 1)
            t = choices.pop()
            v = [a - t * k for a, k in zip(x, K, strict=True)]
            self.assertTrue(
                all(not k or 2 * abs(q) <= abs(k) for k, q in zip(K, v, strict=True))
            )
            self.assertEqual(list(v @ A), [int(j == t) for t in range(B.n)])
            peak = max(peak, max(map(abs, v)))
            total += sum(map(abs, v))
            count += sum(bool(a) for a in v)
        row = next(r for r in P["prices"] if r[0] == i)
        self.assertEqual([peak, total, count], row[1:4])

    def test_all_costs(self):
        for P, D, Q, V, n, w in zip(
            read("binprices"),
            read("dominance"),
            read("binkit"),
            read("kitcounts"),
            [78, 255, 656],
            [(1284, 1869), (4, 88), (43404, 16)],
            strict=True,
        ):
            self.assertEqual(n, len(P["prices"]))
            self.assertTrue(all(k > 1 and not t for k, _, t in D["bound"]))
            self.assertEqual(len(Q["private"]) + n, Q["n"] + 2)
            self.assertEqual(len({t[4] for t in P["prices"]}), len(P["maxima"]))
            self.assertEqual(len({t[5] for t in P["prices"]}), len(P["active"]))
            for a, b, r in D["hulls"]:
                self.assertEqual(
                    r["prices"][0], min(P["prices"], key=lambda t, a=a: t[a])[0]
                )
                self.assertEqual(
                    r["prices"][-1], min(P["prices"], key=lambda t, b=b: t[b])[0]
                )
            self.assertEqual(tuple(t["count"] for t in V["bills"]), w)
            for x, y in zip(Q["stock"][:2], V["bills"], strict=True):
                self.assertEqual(x["size"], y["size"])
                self.assertEqual(y["count"], sum(k for _, k, *_ in y["prices"]))

    def test_second(self):
        cases = read("pairfloor")
        self.assertEqual(
            [(k[0], k[1], len(k[-1])) for k in cases],
            [(6, 6, 0), (6, 7, 62), (7, 7, 0), (7, 8, 0)],
        )
        for kits, n, m in [
            (cases[1][-1], 132, 20),
            (read("tenbins")["solutions"], 429, 2),
        ]:
            self.assertEqual(sum(not errors for _, _, errors in kits), m)
            for kit, counts, errors in kits:
                self.assertEqual(sum(counts) + len(errors), comb(n + 2, 2))
                self.assertEqual(len(kit), len(set(kit)))
                self.assertTrue(all(k > 1 and k % 2 for _, _, k in errors))
        for m, fam in zip(read("binboth"), read("familypair"), strict=True):
            n = m["n"] + 2
            c = m["sizes"]
            self.assertEqual(sum(c), n)
            self.assertEqual(m["binary"][0][0], sum(comb(t, 2) for t in c) + c[0])
            s = m.get("changed", m["certified"])
            self.assertFalse(s["unrepaired"])
            self.assertEqual(sum(k for _, k, _ in s["costs"]), comb(n, 2))
            self.assertEqual(
                sum(comb(x["size"], 2) for x in fam["families"]) + fam["different"],
                comb(n, 2),
            )
            for x in fam["families"]:
                self.assertEqual(
                    sum(t for k, t, _ in x["indices"] if k % 2 == 0), x["binary"]
                )
        big = read("fourteen")
        self.assertEqual(len(big["residual"]) + big["old"], comb(1432, 2))
        self.assertEqual(big["primes"], [[2, 291, 291], [3, 8, 8]])
        self.assertEqual(len({(i, j) for i, j, *_ in big["residual"]}), 299)
        self.assertEqual({q for i, j, q, _ in big["residual"]}, {2, 3})
        self.assertEqual(
            [x["binary"][-1][0] + x["locked"] for x in read("locknine")], [14, 14]
        )
        # Include a zero column in characteristic two, which is fatal
        # against every other column.
        self.assertEqual(pairs([[2, 0], [1, 1], [1, -1]], 2), {(0, 1), (1, 2), (0, 2)})
        self.assertEqual(prices([[1, 0, 0], [0, 6, 5]]), ([[1, 1, [0, 1]]], []))


def rounding(a, k):
    return (2 * a + k) // (2 * k)


class TestSender(TestCase):
    def test_inventory(self):
        shelves = read("shelves")["optimal"]
        costs = [{i for i, *_ in q} for _, q in shelves]
        prices = [sum(1 << j for j in c[0]) for c in shelves]
        S = read("sendstock")
        for names, cuts in S["hits"]:
            for bad, v in zip(costs, cuts, strict=True):
                self.assertTrue(v)
                self.assertEqual([k for k, i in enumerate(names) if i in bad], v)
        cols = {
            sum(1 << j for j, u in enumerate(costs) if i in u)
            for i in set.union(*costs)
        }
        bad = {x | y | z for x, y, z in product(cols, repeat=3)}
        for i in range(16):
            bad |= {k & ~(1 << i) for k in bad}
        eligible = set(range(65536)) - bad
        self.assertEqual(len(eligible), 30276)

        def size(word):
            x = 0
            while word:
                bit = word & -word
                x |= prices[bit.bit_length() - 1]
                word ^= bit
            return x.bit_count()

        self.assertEqual(
            [(i, size(i)) for i in eligible if size(i) <= 17], [(4131, 17)]
        )
        self.assertEqual(sum(1 << k for k in (0, 1, 5, 12)), 4131)
        self.assertTrue(
            all(
                costs[i].isdisjoint(costs[j]) for i, j in combinations([0, 1, 5, 12], 2)
            )
        )

    def test_stars(self):
        d = read("sendstock")
        self.assertEqual(sum(n for k, n in d["margins"]), 65536)
        self.assertEqual(
            d["deletions"], [[[2, 30], [4, 85]], [[3, 30], [5, 5]], [[4, 5]]]
        )
        self.assertEqual({k for _, k, _ in d["stars"]}, set(range(5)))
        forced = {}
        for columns, k, _ in d["stars"]:
            for flips in range(16):
                words = [
                    sum(
                        (((a >> j) ^ (flips >> b)) & 1) << b
                        for b, a in enumerate(columns)
                    )
                    for j in range(5)
                ]
                self.assertEqual(len(set(words)), 5)
                for i, x in enumerate(words):
                    v = tuple(sorted(words[:i] + words[i + 1 :]))
                    self.assertEqual(forced.setdefault(v, x), x)

    def test_mismatches(self):
        for f, e in product(range(1, 5), range(2)):
            cols = [3, 5] + [6 if e else 5] * (2 * f - 2 + e)
            for loss in combinations(range(len(cols)), e):
                U = [x for i, x in enumerate(cols) if i not in loss]
                for r in range(1 << len(U)):
                    tally = [
                        sum(((x >> j) ^ (r >> i)) & 1 for i, x in enumerate(U))
                        for j in range(4)
                    ]
                    self.assertGreater(max(tally), f)
