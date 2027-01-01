"""Loss positions, literal interventions and reverse-price checks for LXII."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

from composition.sixtytwo import horizons_delay as D


def archive(label):
    return json.loads(
        (
            Path(__file__).parent / f"artifacts/campaign62/horizons_{label}.json"
        ).read_text()
    )


class HorizonChecks(unittest.TestCase):
    def test_pure_deletion(self):
        def replies(edges, budget):
            for erase in range(-1, len(edges) if budget else 0):
                remain = [e for j, e in enumerate(edges) if j != erase]
                if all(x != y or u == v for (x, u), (y, v) in combinations(remain, 2)):
                    yield erase

        for truth in (False, True):
            C = [(0, 0), (0, int(not truth)), (1, 0)] * 2
            D = [(0, 0), (0, int(truth))]
            choices = []
            for erase in (-1, 0, 1, 2):
                if all(
                    list(replies(branch, erase < 0))
                    for j, branch in enumerate((C, D, D))
                    if j != erase
                ):
                    choices.append(erase)
            self.assertEqual(choices, [-1] if truth else [0])
            # Binary version. C has two hidden choices before the next
            # instruction, D just one. Each conflicting pair consumes one veto.
            spent = {0: 2 * int(not truth), 1: int(truth)}
            for budget in (0, 1):
                choices = [
                    erase
                    for erase in range(-1, 2 if budget else 0)
                    if all(
                        spent[j] <= budget - int(erase >= 0)
                        for j in (0, 1)
                        if j != erase
                    )
                ]
                self.assertEqual(choices, ([-1, 1] if truth else [0]) if budget else [])

    def test_interventions(self):
        c = archive("clock")
        for truth, veto, works in c["operation"]["channels"]:
            self.assertEqual(works, truth != veto)
        for t in c["operation"]["controls"]:
            self.assertEqual(t["delayed"], t["scale"] + 1)
        p = c["priorities"]
        for row in p["gaps"]:
            self.assertEqual(len(set.intersection(*map(set, row["offers"]))), 2)
            self.assertEqual([len(x) for x in row["pairs"]], [3, 3, 3])
        self.assertEqual(
            [(i, j) for i, j, _ in p["tests"]], [(1, 11), (2, 12), (1, 13), (0, 14)]
        )
        for i, j, results in p["tests"]:
            self.assertEqual([r["price"] for r in results], [3, 2, 1, 2, 1])
            self.assertTrue(all(r["cuts"] and "cells" not in r for r in results[:3]))
        I = c["issue"]
        self.assertEqual(len(I["origins"]), 8)
        for _, seed, n, forced, first in I["necessary"]:
            self.assertIn(seed, [1, 9])
            self.assertEqual(n, 9)
            self.assertEqual([v[0] for v in forced], [3, 4])
            self.assertEqual(first[3], 90 if seed == 1 else 0)
        self.assertTrue(all(I["first"]["rows"][0][2]))

    def test_commitments(self):
        for r in archive("reserves")["boards"]:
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

    def test_signed_stocks(self):
        S = archive("stocks")
        self.assertEqual([x["extra"] for x in S["stocks"]], [[156], [475], [1484]])
        self.assertEqual([x["single"] for x in S["stocks"]], [2, 1, 35])
        for x in S["stocks"]:
            self.assertTrue(all(len(set(e)) == 4 for e in x["ties"]))
            for b in x["results"]:
                n = b["labels"]
                self.assertEqual(n, x["old"] + 1)
                self.assertEqual(b["entries"], 1 + n + comb(n, 2) * (b["p"] - 1))
                self.assertTrue(b["minimum"])
        cube = S["cube"]
        self.assertEqual(cube["paired"], {"1": 49})
        self.assertEqual(cube["combined"], [56, [3]])
        for q, h, v in cube["deletions"]:
            self.assertEqual(v, 2 if q == 3 else 1)

    def test_unpinned(self):
        import numpy as np

        from composition.sixtyone.horizons_hodge import saturation

        walsh = np.array(
            [[(-1) ** (i & j).bit_count() for j in range(64)] for i in range(64)]
        )
        for n in range(1, 8):
            for h in (1, 2):
                supports = [0]
                for r in range(1, 8):
                    if r <= n:
                        omitted = h if r == n else 1
                        supports.extend(8 * r + z for z in range(1, 8) if z != omitted)
                    else:
                        supports.append(8 * r)
                self.assertEqual(
                    saturation(walsh[supports]), 1 + (n % 2 and (h == 1 or n == 1))
                )
        for labels, price in [((1, 2, 3, 1, 1, 1, 2), 1), ((1, 1, 3, 2, 1, 1, 2), 2)]:
            supports = [0]
            for r, b in enumerate(labels, 1):
                supports.extend(8 * r + z for z in (b, 4, 5, 6, 7))
            self.assertEqual(saturation(walsh[supports]), price)
            rainbow = any(
                len({labels[i - 1], labels[j - 1], labels[(i ^ j) - 1]}) == 3
                for i, j in combinations(range(1, 8), 2)
            )
            self.assertEqual(rainbow, price == 1)
        for b, price in ((1, 2), (4, 1)):
            supports = [0, 32, 40, 48, 56]
            supports.extend(8 + z for z in (1, 4, 5, 6, 7))
            supports.extend(16 + z for z in (b, 2, 3, 6, 7))
            supports.extend(24 + z for z in range(2, 8))
            self.assertEqual(saturation(walsh[supports]), price)

    def test_online(self):
        for r in archive("bank")["samples"]:
            a, q, h = r["a"], r["q"], r["h"]
            m = a + q
            self.assertEqual(r["writes"], m + 3 * a + h + 2)
            self.assertEqual(r["patterns"], comb(2 * m + 1, 3))
            self.assertEqual(r["streams"], 2 * comb(2 * m + 1, 2))
            self.assertTrue(all(min(v) >= 0 and sum(v) >= h + 1 for v in r["choices"]))
            # A third point on a secant between binary check points has a 2.
            supports = [set(), *[{j} for j in range(2 * q)], *map(set, r["pairs"])]
            self.assertEqual(len(supports), 2 * m + 1)
            for x, y in combinations(supports, 2):
                self.assertTrue(x ^ y)

    def test_mixed_code(self):
        W = archive("delay")
        for d, row in W["packing"]:
            for h, b in enumerate(row):
                s, T = D.menu(d, h)
                self.assertEqual(b, s)
                for i, j in combinations(range(16), 2):
                    self.assertGreaterEqual(
                        ((T[i] ^ T[j]) >> (s if i // 4 != j // 4 else 0)).bit_count(), d
                    )
        for lag in range(1, 14):
            self.assertGreaterEqual(sum(lag not in x for x in W["signed"]), 2)
        for n, k, live in W["lags"]:
            self.assertEqual(
                set(live), {i for i in range(2, n - 1) if i % 2 or not i % k}
            )

    def test_addresses(self):
        T = archive("travel")
        self.assertEqual([x["routes"] for x in T["trips"]], [41] * 3)
        self.assertEqual([len(x["gains"]) for x in T["trips"]], [0, 0, 19])
        for t in T["trips"]:
            for b in [2, 3]:
                masks = [x for i, x in t[f"orders{b}"]]
                self.assertEqual(
                    sum(u.bit_count() for u in masks), t["best"][str(b)][0]
                )
                self.assertLessEqual(max(u.bit_count() for u in masks), b)
        self.assertEqual(
            [T["third"][k][2]["transport"][2] for k in ["first", "last"]], [23, 15]
        )
        C = archive("axes")
        self.assertIn(281, C[1]["outside"])
        for board in C:
            for prime, values in board["programs"]:
                self.assertLessEqual(len(values), board["b"] + 1)
                self.assertEqual(values[-1] % prime, 0)
                self.assertTrue(all(v % prime for v in values[:-1]))
                for i, x in enumerate(values[1:], 1):
                    self.assertTrue(
                        any(
                            x - a in values[:i] or a - x in values[:i]
                            for a in values[:i]
                        )
                    )

    def test_read_flags(self):
        from composition.sixtyone import horizons_envelope as E

        data = E.old(56, "rankflag")["masses"]
        old = E.old(61, "horizons_envelope")["arms"]

        def cost(T, A, rows, left):
            n = E.weight(rows)
            if T == "stop":
                self.assertTrue(E.pure(rows))
                return 0, 0
            if T == "last":
                return 0, n + (
                    0 if len(A) == 5 else E.weight(E.group(rows, [E.LATER[0]]))
                )
            if T[0] == "ordinary":
                _, j, child = T
                self.assertIn(j - 1, E.LATER)
                self.assertEqual(A, E.FOUR)
                x, y = cost(child, (*A, j - 1), E.group(rows, [j - 1]), left)
                return x, y + n
            j, k, p, q = T
            self.assertIn(j - 1, A)
            self.assertGreater(left, 0)
            a, b = E.flag(rows, j - 1, k)
            x, y = cost(p, A, a, left - 1)
            u, v = cost(q, A, b, left - 1)
            return n + x + u, y + v

        for lo, hi, a, b, i, x, y, (mask, p, q) in archive("flags")["lines"]:
            A, (s, t) = E.ARMS[i]
            rows = E.group(data, A)
            cells = [[], []]
            for v, w in rows:
                bit = mask >> (4 * (v[s - 1] - 1) + v[t - 1] - 1) & 1
                cells[1 - bit].append((v, w))
            self.assertIn(mask, {r[2] for r in old[i]["hull"]})
            P = cost(p, A, cells[0], 3)
            Q = cost(q, A, cells[1], 3)
            self.assertEqual([x, y], [P[0] + Q[0], P[1] + Q[1]])
            self.assertEqual(
                Fraction(a), Fraction(E.M * (old[i]["baseline"] - y), E.weight(rows))
            )
            self.assertEqual(Fraction(b), Fraction(E.M * x, E.weight(rows)))

    def test_denial_release(self):
        from composition.sixty import horizons_prime as lx

        p = archive("clock")["priorities"]
        word = lx.register()
        for block, offset in enumerate([73728, 90112]):
            r = lx.adv.windows(word, offset)
            a, b = p["gaps"][block]["read"]
            for h, k in [(64, 33), (128, 64)]:
                bill, l, u = lx.adv.boxes(r, h, k, 2)
                self.assertEqual(
                    bill, [[41293, 82784], [40791, 81400]][block][h == 128]
                )
                for i, j, proof in p["tests"]:
                    t = proof[-1]
                    self.assertNotIn("cells", proof[-2])
                    P = {tuple(row[:3]): row[4] for row in t["cells"]}
                    G = {}
                    for y in range(128):
                        addr = block * 128 + y
                        s = addr in t["ordinary"]
                        w = int(r[y, j] - r[y, i]) in t["dry"]
                        G.setdefault((s, w), []).append(y)
                        if h != 64:
                            continue
                        x, e, f = P[block, s, w]
                        z = x + (f if addr in t["live"] else e)
                        self.assertEqual(len(z), 3)
                        self.assertEqual(z, sorted(set(z)))
                        L, U = int(l[y, 31]), int(u[y, 31])
                        self.assertTrue(L <= z[0] and z[-1] <= U + 2)
                        if (L, U) == (31, 33):
                            self.assertNotIn(32 + int(r[y, b] - r[y, a]) % 3, z)
                    for ids in G.values():
                        self.assertTrue((l[ids].max(0) <= u[ids].min(0)).all())
                    for s in [False, True]:
                        ids = G.get((s, False), []) + G.get((s, True), [])
                        self.assertTrue((l[ids, :j].max(0) <= u[ids, :j].min(0)).all())

    def test_partial_images(self):
        from composition.sixtytwo.horizons_slots import tables

        X = archive("slots")
        self.assertEqual(len(X["excluded"]), 87)
        self.assertEqual(sum(v[0] for v in X["excluded"].values()), 12508)
        self.assertTrue(all(v[1][0] > 0 for v in X["excluded"].values()))
        self.assertEqual(
            Counter(x[2] for x in X["plans"]),
            {"individual": 87, "pair": 29, "passes": 25},
        )
        c, fees, visible, price = tables((0, 0), 0)
        _, p, q, n, a, b, x, y, pairs = X["direct"]["0"]
        self.assertEqual(c, n)
        self.assertEqual((a, b), (fees[p[0]], fees[q[0]]))
        zero = (0, 0, 0)
        self.assertEqual(price((1, 55, 28), zero), 124)
        self.assertEqual(x, price(tuple(p), zero))
        self.assertEqual(y, price(zero, tuple(q)))
        self.assertTrue(visible(*p) and visible(*q))
        self.assertEqual(c - fees[p[0]] - fees[q[0]], 114)
        for t, z in pairs:
            self.assertTrue(visible(*t))
            self.assertEqual(price(tuple(p), tuple(t)), z)
        self.assertEqual([z for t, z in pairs], [120, 114, 114])
