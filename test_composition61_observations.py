"""Campaign LXI. Cross-check labelled interventions and their physical prices."""

import unittest
from fractions import Fraction as Q
from itertools import pairwise
from math import comb

from composition.fiftynine.nine import LINES, TARIFF, permute
from composition.fiftyseven.choicesbase import past
from composition.sixty.observations_deadlines import verify as deadline
from composition.sixty.observations_radial import intervals
from composition.sixty.observations_reports import verify
from composition.sixtyone.observations_glue import N


def read(name):
    return past(61, "observations_" + name)


class ObservationTests(unittest.TestCase):
    def test_start_components(self):
        D = read("starts")
        self.assertEqual([x[:2] for x in D["gap"]], [[3, 5], [2, 9]])
        for row in D["ladder"]:
            k, n, f, q = row["k"], row["n"], row["f"], Q(row["D"])
            self.assertEqual(n, 4 * row["m"] ** 2)
            self.assertEqual(k, 8 * n)
            self.assertEqual(len(row["chart"]), 2 * row["m"])
            for index, (j, p, v, x, y, r) in enumerate(row["chart"]):
                t = Q(p)
                self.assertEqual(t, Q(2 * n * n, j) - 2 + index % 2)
                offers = [(k + 1) * t, q + 2 * t, q - Q(row["kink"]) + 3 * t]
                self.assertEqual(offers[r], min(offers))
                for u, s in ((x, 2), (y, 3)):
                    self.assertEqual(5 + f + min(offers[:s]) - Q(v), Q(u))
                    self.assertEqual(Q(u) > 0, index % 2 == 0)

    def test_deadlines(self):
        X = read("deadlines")
        self.assertEqual(sum(a + b for n, a, b in X["counts"]), 720)
        self.assertEqual(
            [[bool(t) for t in s] for s in X["swaps"]],
            [[i == 4, i >= 2] for i in range(1, 5)],
        )
        self.assertEqual(X["anti"][-1][0], 40)
        self.assertEqual(X["urgent"][-1][0], 24)
        for t in X["tight"]:
            m = t["m"]
            D = [(2 * i, -1, 2 * i) for i in range(1, m + 1)] + [(-1, 2 * m, 2 * m)] * (
                2 * m + 1
            )
            self.assertTrue(deadline(D, 2 * m, t["word"]))
            self.assertTrue(
                {(2 * i, 2) for i in range(1, m)} <= set(map(tuple, t["marks"]))
            )

    def test_separators(self):
        X = read("anchors")
        self.assertEqual(X["shells"]["total"], 48)
        self.assertEqual(X["cubes"]["counts"], [[1, 2048, 15], [8, 1152, 120]])
        self.assertEqual(X["cubes"]["old"], [70, 72, 70])
        for key in ("path", "cycle", "reserved"):
            t = X[key]
            n = t["n"]
            a = len(t["weights"])
            self.assertEqual(t["extra"], 2 * a)
            self.assertEqual(t["degrees"][:a], [2 * n - 3] * a)
            occupied = [tuple(w) for L in t["cells"] for w in L]
            self.assertEqual(len(set(occupied)), comb(n, 2) - t["empty"])
            self.assertEqual(len(occupied), len(set(occupied)))
            for i, edge, top in t["matching"]:
                w = t["weights"][i]
                self.assertEqual(sum(w[v] for v in edge), 0)
                self.assertLess(sum(w[v] for v in top), 0)
                self.assertEqual(len(set(edge) & set(top)), 1)
        self.assertEqual(X["reserved"]["reserved"][1], 16)

    def test_three_missing_directions(self):
        D = read("split")
        self.assertEqual(D["cuts"], [35, 420])
        self.assertEqual(max(k for k, n in D["stars"]), 2)
        for j, census in enumerate(["three", "four"], 3):
            self.assertEqual(sum(m for i, b, m in D[census]), (1 << (1 << j)) - 1)
        for S, pattern in zip(D["labels"], [[2, 16, 16], [5, 5, 16]], strict=True):
            self.assertEqual([len({r[i] for r in S}) for i in range(3)], pattern)
            self.assertEqual(len(S), 16)

    def test_star_quotient(self):
        # Distinguish the set of occupied fibres from a single anchor menu.
        lines = [
            a
            for a in range(128)
            if all(
                sum(a >> (i - 1) & 1 for i in range(1, 8) if i >> j & 1) % 2 == 0
                for j in range(3)
            )
        ]
        self.assertEqual(len(lines), 16)
        moves = [
            [
                sum(
                    1 << lines.index(x ^ v)
                    for v in lines
                    if v.bit_count() == 3 and v >> j & 1
                )
                for j in range(7)
            ]
            for x in lines
        ]
        small = []
        for m in range(1, 1 << 16, 2):
            if m.bit_count() > 10:
                continue
            labels = 0
            for i, V in enumerate(moves):
                if not (m >> i & 1):
                    continue
                here = sum(1 << j for j, t in enumerate(V) if t & m == t)
                if not here:
                    break
                labels |= here
            else:
                if labels.bit_count() >= 6:
                    small.append(m.bit_count())
        self.assertEqual(small, [10] * 210)

    def test_sensors(self):
        D = read("forest")
        self.assertEqual(len(D["equal"]["types"]), 1)
        for key, r in (("fixed", 6), ("hidden", 5)):
            g = D[key]
            self.assertEqual((len(g["initial"]), len(g["optional"])), (15 - r, r))
            self.assertEqual(len(g["escapes"]), 0 if r == 6 else 2)
            for A, proof in g["escapes"]:
                self.assertTrue(proof)
                for x, W in proof:
                    self.assertIn(x, A)
                    sets = [set(map(tuple, T)) for y, T in W if T]
                    self.assertFalse(set.intersection(*sets))

    def test_signed_cuts(self):
        D = read("digits")
        self.assertEqual([r["first_empty"] for r in D["branches"]], [40, 5])
        for r in D["branches"]:
            self.assertEqual(r["first_empty"], 1 + len(r["positive"]))
            self.assertEqual(r["faces"][-1][-1], 0)
            self.assertGreater(r["valuation"][-1][-1], r["valuation"][-2])
            self.assertEqual(r["extended"][-1][-1], 0)
        for Z, n, T, v in D["shared"]["deep"]:
            self.assertEqual(n + [0], v["goal"])
            self.assertEqual(len(v["menu"]), len(Z) + 1)
        self.assertEqual(D["ties"]["settings"][0][2], 5)
        for B, V, m, C in D["ties"]["settings"]:
            for f, t in zip(V, C, strict=True):
                for i in range(1 << len(B)):
                    self.assertEqual(
                        sum(v for j, v in enumerate(t) if i & j == j), f >> i & 1
                    )
        for w, controls, partial, allwords in D["tails"]:
            self.assertEqual(len(controls), 20)
            self.assertEqual([v[0] for v in partial], [111, 263])
            self.assertTrue(allwords[-2][-1] and not allwords[-1][-1])

    def test_live(self):
        D = read("live")
        self.assertEqual(len(D["exception"]), 8)
        for k in ("first", "second"):
            r = D[k]
            self.assertEqual(r["contrast"], 4 * (max(r["delta"]) - min(r["delta"])))
        for g in D["coupled"]:
            for key, expect in (("shared", g["seventh"]), ("local", 0)):
                X = g[key]
                cost = sum(
                    (-1) ** (7 - i.bit_count()) * v
                    for i, v in enumerate(X)
                    if not i & 64
                )
                self.assertEqual(cost, expect)
            self.assertGreater(g["seventh"], 0)

    def test_late_sales(self):
        s = read("sales")
        pairs = {(h, c): n for (h, c), n in s["pairs"]}
        for h in (0, 2):
            self.assertEqual(sum(n for (k, c), n in pairs.items() if k == h), 861)
            self.assertEqual(pairs[h, "switch"], 39)
            self.assertTrue(
                any(
                    k == h and bill == [24, 12] and c == "switch"
                    for k, m, bill, c, v in s["examples"]
                )
            )

    def test_guard_truth(self):
        D = read("guard")
        for r in D["first"][1]:
            w = r["read"] + r["suffix"]
            self.assertTrue(intervals(w))
            self.assertFalse(intervals(r["other"] + r["suffix"]))
            self.assertTrue(
                all(not (a & b & 1) for a, b in pairwise([0, *r["suffix"]]))
            )
            V, t = r["truth"]
            for j, c in enumerate(w):
                self.assertEqual(t % 4, c)
                z = ((V + 1) >> (2 * j)) * 9**j
                self.assertTrue((2 * t - 1) ** 2 < z - 2 and z < (2 * t + 1) ** 2)
                if j < len(r["d"]):
                    t = (3 * t + r["d"][j]) // 2

    def test_spectra(self):
        d = read("halves")["demos"]
        self.assertEqual([q["drops"] for _, q in d], [112, 106])
        p, q = [t["g"] for c, t in d]
        self.assertEqual([i for i in range(128) if p[i] != q[i]], [22, 25, 86, 89])
        for S, x in d:
            self.assertEqual(len(x["before_after"]), 336)
            self.assertTrue(all(s in x["before_after"] for s in S))
            self.assertEqual(sorted(x["g"]), list(range(128)))

    def test_lookup(self):
        X = read("lookup")
        self.assertEqual(X["lower"]["primary_choices"], 3200)
        self.assertEqual(len(X["lower"]["extra"]), 317)
        self.assertEqual(sum(n for _, n in X["lower"]["first_rejection"]), 317)
        codes = {v: i for i, S in enumerate(X["codes"], 1) for v in S}
        self.assertEqual(len(codes), 15)
        self.assertEqual(sum(len(x[-1]) for x in X["upper"]), 13)
        for h, q, S, plans in X["upper"]:
            for k, T, L, Z in plans:
                issued = {}
                for j, label, Y, r in L:
                    issued[j] = [min(codes.get(v % 858, 0), k - 1) for v in Y]
                    self.assertEqual(r, issued[j])
                self.assertEqual(verify(issued, S, k, T), Z)
                self.assertEqual(max(j for j, n in Z), 7 - k)

    def test_slice_costs(self):
        D = read("glue")
        s = D["proof"]
        self.assertEqual(len(s["local"]), 95)
        self.assertEqual(sum(n for tag, n in D["letters"]), 1680)
        g, c = s["good"], s["aligned"]
        self.assertGreater(
            9 ** (18 * 248) * g**242 * (7 * c) ** 6, N ** (18 * 248) * 5**6
        )
        for m, h, r, j, x, y, k, t, l in s["local"]:
            self.assertEqual(t, 2 * (m - 6) + 2 * (h + 3 * r - 9) + h)
            self.assertGreater(l * g ** (m - 7) * 5**t, c ** (m - 6) * 7**t)

    def test_late_blocks(self):
        D = read("clocks")
        self.assertEqual(D["games"], 148)
        self.assertEqual(sum(len(x) for g, i, x in D["strict"]), 8)
        for n, buy, remove in D["repairs"]:
            self.assertEqual(
                buy, [2**n, 2**n + 2, 8**n - 2 * 5 ** (n - 1) + 3 ** (n - 2)]
            )
            for h, (a, b, c) in remove:
                self.assertEqual((a, b), (2**n, 3**n - h))
                self.assertEqual(c - 7**n, 2 * h - 1 if h <= n else 4 * h - 2 * n - 2)

    def test_nine(self):
        D = read("triangles")
        for parents, t, unique, histo in D["controls"]:
            self.assertEqual(sum(n for m, n in histo if m), 729)
        self.assertEqual(len(D["regular"]), 189)
        for row in D["regular"] + D["difficult"]:
            s, x, y, z, fees, _limits = row[-1]
            self.assertEqual(x + y + z, comb(s + 8, 8))
            if z:
                self.assertEqual(sum(fees), 49)
        self.assertEqual(
            sum(not t[-1][3] and t[1] + t[2] <= 49 for t in D["regular"]), 63
        )
        self.assertEqual(sum(not t[-1][3] for t in D["difficult"]), 68)
        w = tuple(map(tuple, past(59, "nine")["difficult"]["parents"]))
        H = TARIFF[48]
        ops = []
        for p, g, h in permute(w):
            b = []
            for k in H:
                r = [k // 81, k // 9 % 9, k % 9]
                b.append(
                    H.index(
                        sum(
                            9 ** (2 - i) * LINES.index(g[i][LINES[r[p[i]]]])
                            for i in range(3)
                        )
                    )
                )
            ops.append(([b.index(j) for j in range(9)], h))
        counts = {}
        for x, row in D["difficult"]:
            k = len({tuple(h[x[i]] for i in b) for b, h in ops})
            key = (49 - row[0], int(not row[3]))
            counts[key] = counts.get(key, 0) + k
        self.assertEqual(sum(counts.values()), 19683)
        self.assertEqual(counts[47, 1] + counts[48, 1], 2220)
