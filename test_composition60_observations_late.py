"""Last actions under one receipt, a hidden seam and a paid pointer gate."""

import unittest
from itertools import product

from composition.fiftynine.ringshift import family, rise, signed, strip
from composition.fiftyseven.choicesbase import past
from composition.sixty import observations_clusters as clusters
from composition.sixty import observations_divided as divided
from composition.sixty import observations_rings as rings


def panel(key):
    return past(60, "observations_" + key)


class FinalActions(unittest.TestCase):
    def test_arrivals(self):
        for mode, bank in panel("arrivals").items():
            self.assertEqual(len(bank["issue"]), 60)
            self.assertEqual(bank["total"], sum(t[0] for t in bank["issue"]))
            self.assertEqual(bank["total"], 263)
            self.assertEqual(bank["issue"][51], [2, 45, 26])
            self.assertEqual(bank["unrestricted"], [1, 1116])
            self.assertEqual(
                bank["decisions"],
                [[1, 0, 780], [3, 7, 845], [5, 0, 791], [6, 2, 594], [7, 1, 1116]],
            )
            _, n, masks, pair, triple = bank["menus"]
            self.assertEqual(n, 205 if mode == "first" else 217)
            if mode == "recent":
                self.assertEqual(triple, [18, 359, 863])
                self.assertNotIn(63, masks)
                self.assertEqual(pair, [12, 51])
                self.assertTrue(
                    all(any(k >> j & 1 for k in bank["rescues"]) for j in range(6))
                )
            for v, w, S in bank["scripts"]:
                self.assertEqual([R[-1][1] for R in S], [180, 809, 845, 486])
                self.assertEqual([R[-1][4] for R in S], [5, 0, 7, 2])
                for i, R in enumerate(S):
                    self.assertEqual(
                        [r[0] for r in R], [0, 0, 10, 30, 10, 30, 40 + v, 50, 51]
                    )
                    self.assertEqual(R[6][1], [180, 809, 845][v])
                    self.assertEqual(R[7][1], [180, 809, 845][w])
                    self.assertTrue(all(r[-1] >= 9 - k for k, r in enumerate(R[:8])))
                    self.assertGreaterEqual(R[0][-1], 9 + int(mode == "recent"))
                    self.assertEqual(bool(R[-1][-1]), v != w or (i < 3 and i != v))
            self.assertTrue({3, 5, 6} <= {w[0] for w in bank["decisions"]})

    def test_charges(self):
        old = past(56, "tripleclock")
        entries = panel("charges")
        self.assertEqual(len(entries), 8)
        seen = set()
        for case, prices, lanes in entries:
            seen.add((case[2], case[3]))
            if case[-1] == 11:
                self.assertIn([case, 23, lanes], old)
            if case[-1] != 11:
                tariffs = {
                    (5, 0): (5831, 5543, 5526, 27042),
                    (5, 1): (6715, 5190, 5263, 28150),
                    (423, 0): (6884, 5404, 5312, 25997),
                    (423, 1): (9852, 7381, 7021, 38384),
                }
                low, x, y, high = tariffs[case[-1], case[2]]
                self.assertEqual(
                    [[w[0] for w in pair] for pair in prices],
                    [[-low, -low], [-x, -high], [-low, -low], [-y, -high]],
                )
            for row, (_, _, _, a, b, tape) in zip(prices, lanes, strict=True):
                for i, (base, allocated) in enumerate(row):
                    self.assertEqual(allocated, base - [a, b][i])
                    self.assertLessEqual(base, 0)
                    self.assertLess(allocated, 0)
                    self.assertEqual(len(tape[i + 3]), 1)
                    self.assertEqual(tape[i + 3][0][-4:-2], [-base, 0])
        self.assertEqual(seen, set(product(range(2), (5, 11, 423))))

    def test_thresholds(self):
        controls = past(55, "predecessors")
        earlier = past(56, "sidebill")["orders"]
        added = panel("charges")[:4]
        left, right = [], []
        for lane, rev, h, M in past(58, "observations")["exchange"]:
            prices = next(t[3] for t in earlier if t[2] == h)
            for R in M:
                # All clients of a class really have the same endpoints,
                # including their sheet bit, on every available path.
                C = R["projection"] + [6, 6, 7, 7]
                cases = [t[0] for t in controls] + [t[0] for t in added]
                for i in range(8):
                    self.assertEqual(
                        len(
                            {
                                (t[0], t[3])
                                for t, j in zip(cases, C, strict=True)
                                if i == j
                            }
                        ),
                        1,
                    )
                for a, (old, _) in enumerate(prices):
                    fee = old + [p[lane + 2 * rev][a] for _, p, _ in added]
                    for V in zip(*fee, strict=True):
                        bounds = []
                        for i in range(8):
                            S = [v for j, v in zip(C, V, strict=True) if j == i]
                            bounds.append((min(S), max(S)))
                        neg = sorted(x for x in bounds if x[1] < 0)
                        pos = sorted(x for x in bounds if x[0] > 0)
                        self.assertEqual((len(neg), len(pos)), (6, 2))
                        for group in (neg, pos):
                            end = group[0][0]
                            for l, r in group:
                                self.assertLessEqual(l, end)
                                end = max(end, r)
                        left.append(max(r for l, r in neg))
                        right.append(pos[0][0])
        self.assertEqual((max(left), min(right)), (-3597, 3370))

    def test_shift(self):
        D = panel("tail")
        prior = 1
        for t, shift, extra, both in D["totals"]:
            self.assertEqual(shift + extra + both, prior * len(signed(t)))
            prior = both
        self.assertEqual(len(D["tails"]), D["totals"][-2][-1])
        self.assertEqual(D["extension"], signed(10))
        for *w, shift, actual in D["tails"]:
            self.assertEqual(actual & ~shift, 0)
            self.assertEqual(w[-5:], D["upper"])
            self.assertTrue(all(x in signed(9 - i) for i, x in enumerate(w)))

        def check(w, offset, c):
            if not c:
                return
            z, mark = c
            a = b = 0
            full = (2 << len(w)) - 1
            keep = sum(1 << j for j in range(full + 1) if j.bit_count() <= 4)
            for h in rise(int(mark, 16)):
                a ^= h
                y = (offset + sum(w[i] << i for i in rise(h))) & full
                s = y
                while s:
                    b ^= 1 << s
                    s = (s - 1) & y
                b ^= 1
            self.assertEqual(a, z)
            self.assertNotEqual(z, 0)
            self.assertEqual(b & keep, 0)

        for tag, x, w, c, d in D["sample"]:
            self.assertEqual(bool(c), tag == 0)
            self.assertEqual(bool(d), tag < 2)
            check(w, x // 2, c)
            check([x, *w], 0, d)

    def test_reflection(self):
        data = panel("tail")
        # Count choices of five low weights and a selected subset.
        G = [1] + [0] * 511
        n = 1
        for i in range(5):
            low = signed(10 - i)
            n *= len(low)
            G = [
                len(low) * G[j] + sum(G[(j - (w << i)) & 511] for w in low)
                for j in range(512)
            ]
        high = sum(w << (5 + i) for i, w in enumerate(data["upper"]))
        self.assertEqual(sum(G[31::32]), n)
        self.assertEqual((-1 - high) % 512, 351)
        self.assertEqual(4 * n - 2 * G[351], 3737156)
        self.assertTrue(all(x[-2:] == [0, 0] for x in data["tails"]))

    def test_clusters(self):
        P = panel("clusters")
        self.assertEqual(len(P["local"]), 30)
        self.assertEqual(
            P["transitions"],
            [[79, 430, 430, 2745, 0], [430, 282, 430, 0, 328], [282, 282, 282, 0, 0]],
        )
        a, b, delta = P["pair"]
        A, B = strip(a), strip(b)
        for p in (1, 3, 4, 5, 6, 12):
            left = set(family(A, p))
            right = set(family(B, p))
            self.assertLessEqual(left, right)
            self.assertEqual(
                [list(rise(m)) for m in sorted(right - left)], delta if p == 4 else []
            )
        for V, expect in ((A, 3), (B, 4)):
            Z = [V[i][0] for i in [1, 3, 4, 11]]
            self.assertEqual(clusters.charge(101, Z, 4), expect)
            self.assertEqual(clusters.charge(101, Z, 5), 4)

    def test_divided(self):
        P = panel("divided")
        for i, arms in enumerate(P["arms"]):
            self.assertEqual(len(arms), 32)
            for h, order, good, coeff in arms:
                self.assertEqual(bool(coeff), i == 0 and h & 17 != 17)
                self.assertEqual(all(good), bool(coeff))
        for t, Z, prices, (S, q, u, l) in P["mixed"]:
            self.assertEqual(sorted(S), sorted(Z))
            G = S[:u]
            scale = q - divided.scale(t, G)
            self.assertGreaterEqual(scale, 0)
            for z, cost in zip(Z, prices, strict=True):
                if z not in G:
                    self.assertGreaterEqual(scale + divided.scale(z, G), cost)
            R = S[:l]
            c = dict(zip(Z, prices, strict=True))
            m = max([0] + [divided.scale(z, [t, *R]) - c[z] for z in R])
            self.assertEqual(divided.scale(t, R) - m, q)

        B = strip((2, 0, 2, 0))
        T = [B[i][0] for i in [1, 2, 3, 4, 11]]
        for a, b in product((0, 1), repeat=2):
            Y = dict(zip(T, [a * 500, b * 125, 0, 0, 0], strict=True))
            _, _, C = divided.interpolate(Y, dict.fromkeys(T, 4), True)
            self.assertEqual(bool(C), a == b)

    def test_rings(self):
        D = panel("rings")
        need = 1
        L = [m for v, m in D[0][-1]]
        self.assertEqual(max(sum(m >> j & 1 for m in L) for j in range(20)), 505)
        self.assertEqual(
            [L[i] for i in (45, 71, 1)],
            [128 + 4096, 128 + 131072, 4096 + 131072],
        )
        for p, q, meta, records in D:
            self.assertEqual(p, need)
            need = q + 1
            self.assertEqual(len(records), 625)
            self.assertEqual(meta["mean"], sum(v for v, r in records))
            self.assertTrue(all(m & meta["menu"] for v, m in records))
            # Singleton requirements certify minimality if they account
            # for the entire named set.
            self.assertLessEqual(
                set(rise(meta["menu"])),
                {m.bit_length() - 1 for v, m in records if m.bit_count() == 1},
            )
            self.assertGreaterEqual(meta["blind"][0], meta["mean"])
            self.assertEqual([m for v, m in records], L)
            self.assertEqual(meta["blind"][1], 17)
            self.assertEqual(
                (meta["blind"][0] - meta["mean"]) * 1280, 23 * 625 * rings.UNIT
            )
            for i, (count, total, worst, late, fee, larger) in enumerate(meta["moves"]):
                self.assertEqual(count > 0, total > 0)
                self.assertEqual(late > 0, fee > 0)
                self.assertEqual(
                    count,
                    sum(
                        not records[k][1] & records[k + 5 ** (3 - i)][1]
                        for k in range(625)
                        if k // 5 ** (3 - i) % 5 < 4
                    ),
                )
            # Actual incidence for a small panel across all transitions.
            for c in ((0, 0, 0, 0), (0, 2, 2, 4), (1, 4, 0, 3), (4, 1, 1, 4)):
                j = sum(t * 5 ** (3 - i) for i, t in enumerate(c))
                F = family(strip(c), p)
                self.assertEqual(F, family(strip(c), q))
                self.assertEqual(records[j], [rings.value(F), rings.roots(F)])
        self.assertEqual(need, 13)
        A, B = (family(strip((4, 1, k, 2)), 1) for k in (2, 3))
        premium = [
            j
            for j, (X, Y) in enumerate(zip(rings.after(A), rings.after(B), strict=True))
            if rings.moveprice(X, Y)[0]
        ]
        self.assertEqual(premium, [4, 5, 6, 7, 14, 15])
