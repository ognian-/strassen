"""Independent checks for the LVIII observation panel."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, product

from composition.fiftyeight._observations_guards import words
from composition.fiftyfive.changebill import D, L
from composition.fiftysix.commonorbit import directed, signvec, support, transfers
from composition.fiftysix.momentguard import ORDER, encode, family, registers
from composition.fiftysix.raystrip import profile, strip
from composition.fortyseven.common import past

A = past(58, "observations")


class Check(unittest.TestCase):
    def test_faces(self):
        for req, kind, k, F, I in A["faces"]:
            if req != 3 or kind != "busy":
                continue
            if k == 2:
                self.assertEqual(
                    I[0], [["2/13", "12/13"], ["1", "41/39"], ["43/39", "None"]]
                )
            if k >= 3:
                self.assertEqual(I[0], [["43/39", "None"]])
            if k == 3:
                for P in F:
                    if P == [[6, 0, 3]]:
                        continue
                    self.assertTrue(
                        any(13 * x + 14 * z >= 79 and y >= 4 for x, y, z in P)
                    )

    def test_harmonics(self):
        H = A["harmonics"]
        self.assertEqual(H["exchange"][0][4], [4, 39, 40])
        self.assertEqual(H["exchange"][0][5], [5, 41, 41])
        T = transfers()
        for i, j, base, cost, _, P, pay, end in H["B"]:
            self.assertEqual(sum(v for k, v in cost), 3840)
            h = signvec(T[ORDER][i], j, 64)
            self.assertEqual(
                end, support([x if b not in P else -x for b, x in enumerate(h)])
            )
            self.assertLess(end, base[1])
            self.assertEqual(
                directed([x ^ 64 if x % 64 in P else x for x in range(128)]), pay
            )
        fees, perm = H["stock"]
        self.assertEqual(directed(perm), [2388, 258])
        self.assertEqual(fees[-1], [2388, 258])
        for name, f in T.items():
            if name == "labels":
                continue
            for w in f.values():
                for j in range(11):
                    h = signvec(w, j, 64)
                    v = [0] * 128
                    for k, u in enumerate(perm):
                        v[u] = h[k % 64] * (1 if k < 64 else -1)
                    self.assertLess(support(v), support(h))

    def test_paths(self):
        U = A["paths"]
        self.assertEqual(len(U["low"]), 13)
        self.assertTrue(all(z < 64 for z, v in U["low"]))
        self.assertEqual(min(z for z, v in U["local"] if v[3] >= 8), 46)
        B = [{x for x in range(64) if (x ^ j).bit_count() <= 1} for j in range(64)]
        self.assertEqual(max(len(s & t) for s, t in combinations(B, 2)), 2)
        self.assertEqual(len(B[0] | B[1]), 12)

    def test_controller(self):
        v, T, c, lo, checks = A["digits"]["primary"]
        self.assertEqual([lo, v, c], [131, 135, [24, 4]])
        self.assertEqual(checks[-1][:2], [8, 255])
        W, p, b = family(ORDER)
        C = [encode(y) for y in registers(W).values()]
        found = {}
        value = 0
        for i, z in enumerate(p[1]):
            n = T
            steps = []
            pos = Counter()
            while len(n) > 1:
                g = n[0]
                reply = C[g][pos[g]] >> i & 1
                pos[g] += 1
                steps.append(reply)
                n = n[2 + reply]
            value += z * len(steps)
            self.assertEqual(found.setdefault(tuple(steps), b[1][i]), b[1][i])
        self.assertEqual(value, v)
        w, record = A["digits"]["ten"]
        self.assertEqual(len(w), 10)
        values = [
            sum(x << j for j, x in enumerate(w) if u >> j & 1) % 1024
            for u in range(1024)
        ]
        self.assertEqual(len(set(values)), 1024)
        self.assertEqual(len(record[0]), 10)
        self.assertEqual([q[-1][-1] for q in A["digits"]["projected"]], [12930, 16126])

    def test_minors(self):
        F = A["rdic"]
        self.assertEqual(list(map(len, F["trusted"])), [15, 0])
        self.assertEqual(list(map(len, F["actions"])), [64, 16, 1])
        self.assertEqual(F["actions"][2], [128])

    def test_union(self):
        S = A["union"]
        self.assertEqual(len(S), 37)
        for i, _, cases in S:
            if i not in (0, 6, 7):
                continue
            for _, _, (answers, acts) in cases:
                self.assertTrue(acts)
                for v, H, n in answers:
                    self.assertEqual(
                        n, sum(any((t & u) == u for u in H) for t in range(2048))
                    )
                    self.assertFalse(
                        any((a & b) in (a, b) for a, b in combinations(H, 2))
                    )
        self.assertEqual(S[0][2][0][2][0][1], [2, [144, 232, 640], 800])
        self.assertEqual(S[0][2][1][2][0][1], [2, [144], 512])

    def test_urgent(self):
        for m, d, C, r in A["incidence"]:
            self.assertEqual(d, m // 2 + 4)
            self.assertEqual(r, 4 * m)
            self.assertEqual(sum(k for (t, e), k in C if not e), 2 * m)
            self.assertEqual(max(t for (t, e), k in C), d)

    def test_bank(self):
        costs = []
        old = past(56, "sidebanks")["orders"]
        for (lane, rev, prefix, L0), q in zip(A["exchange"], old, strict=True):
            self.assertEqual([lane, rev, prefix], q[:3])
            costs.append([z["depth"] for z in L0])
            for z in L0:
                g = z["projection"]
                self.assertGreaterEqual(min(Counter(g).values()), 2)
                self.assertEqual([z["support"][j] for j in g], q[-3])
                self.assertEqual([z["side"][j] for j in g], q[-2])
                R = z["rows"]
                code = {(c, s, m): i for c, s, m, i in z["program"]}
                for j in range(6):

                    def run(c, s, used, j=j, runref=None, z=z, code=code, R=R):
                        votes = {z["support"][k] for k in range(6) if (c | s) >> k & 1}
                        self.assertIn(z["support"][j], votes)
                        self.assertLessEqual(used.bit_count(), z["depth"])
                        if len(votes) == 1:
                            return
                        col = code[c, s, used]
                        self.assertFalse(used >> col & 1)
                        values = (
                            {r[col] for r in R} | {-1} if c >> j & 1 else {R[j][col]}
                        )
                        for u in values:
                            mask = sum(1 << l for l, r in enumerate(R) if r[col] == u)
                            runref(
                                c & mask,
                                (s & mask) | (c & ~mask),
                                used | 1 << col,
                                j,
                                runref,
                            )

                    run(63, 0, 0, j, run)
        self.assertEqual(costs, [[5, 4], [5, 4], [4, 4], [5, 4]])

    def test_tariff(self):
        for x, y, _ in A["transport"]["vertices"]:
            t, h = Q(x), Q(y)
            for i, j, a in ((4, 5, 1), (5, 4, 0)):
                self.assertTrue(
                    all(
                        t * int(D[i, k]) + int(L[a, k, j]) >= 9 * t + h
                        for k in range(15)
                        if k != 2
                    )
                )

    def test_star(self):
        for n, q, d, proof in A["lifts"]:
            if not proof[0]:
                continue
            _, _, a, b, rows, witness = proof
            self.assertEqual(a * b, d)
            fail = []
            for U in combinations(range(n), q):
                e = [sum(r[j] for j in U) - c for r, c in rows]
                labels = [i for i, x in enumerate(e) if x > 0]
                labels.extend(i + d for i in range(1, len(e)) if e[0] + e[i] >= 0)
                self.assertLessEqual(len(labels), 1)
                fail.extend(labels)
            self.assertEqual(sorted(fail), list(range(2 * d + 1)))
            self.assertGreaterEqual(len(witness), 2 * d + 1)

    def test_rights(self):
        for f, j, a, b, n, r, s, c, _, _, e, h in A["rights"]:
            self.assertGreaterEqual(c, max(r, s) if j == 1 else 0)
            if j == 1 and f == 2:
                self.assertEqual([r, s, c], [14, 13, 21])
            for v in (e, h):
                if v:
                    self.assertEqual((v[3] >> v[5] & 1) ^ (v[4] >> v[5] & 1), 1)
        R = words(4, 1)
        for past4 in product(range(4), repeat=4):
            for nxt in range(4):
                z = set()
                end = list(past4) + [nxt]
                # Midpoints of every adjacent pulled-back clipping grid.
                for v in range(-161, 162, 2):
                    X = {v}
                    for i, (l, r) in enumerate(pairwise(end)):
                        X = {
                            3 * p + 2**i * 324 * d
                            for p in X
                            for d in range(-2, 3)
                            if (d - 2 * r + 3 * l) % 4 == 0
                            and abs(3 * p + 2**i * 324 * d) < 324 * 2**i
                        }
                        if not X:
                            break
                    if X:
                        z.add(nxt)
                        break
                self.assertEqual(bool(z), bool(R.get(past4, 0) >> nxt & 1))

    def test_north(self):
        self.assertEqual(
            [(n, v) for _, _, i, n, v in strip((0, 0)) if n in (86, 96, 101, 151)],
            [(86, 0), (96, 0), (101, 125), (151, 0)],
        )
        self.assertEqual([r[0] for r in A["joint"]], [3, 3, 3, 6])
        N = A["north"][-1]
        self.assertEqual([len(x) for x in N["menus"]], [2, 4, 6, 12])
        self.assertEqual(N["uniform"][-1], ["2837/800", 2])
        for cuts, t, axes, positions, price in A["return"]["sources"]:
            self.assertEqual(t, sum(1 << j for j in axes))
            self.assertEqual(len(positions), 4)
            self.assertEqual(price, "9/8")
            P = strip(cuts)
            for m in range(16):
                self.assertEqual(
                    profile([P[j] for i, j in enumerate(axes) if m >> i & 1], True)
                    is None,
                    m == 15,
                )
