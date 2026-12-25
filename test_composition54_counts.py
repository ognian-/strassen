"""Replay held client games without the projected ten-client solver."""

from functools import cache
from itertools import combinations
from unittest import TestCase

from composition.fiftyfour._counts import FULL, losses, subs
from composition.fiftyfour.common import old, past
from composition.fiftythree.countcodes import build, charts, reply


@cache
def games():
    G = build()
    return {i: charts(G[i]) for i in sorted(G)}


@cache
def usable(u, v):
    D = {i for i, f in games().items() if f(u, v)}
    return sum(
        1 << j for j, (a, b) in enumerate(combinations(games(), 2)) if a in D and b in D
    )


def check_length(L):
    return sum(1 << (max(L) - x) for x in L) <= 1 << max(L)


class TestDeferred(TestCase):
    def test_control(self):
        z = past(54, "countsets")
        self.assertEqual(z["controls"], old("countcodes"))
        self.assertEqual(len(z["signatures"]), 46)
        self.assertEqual([len(x["cases"]) for x in z["stocks"]], [8, 131, 2, 0])
        self.assertEqual([z["stocks"][j]["minimal"] for j in (0, 2)], [[762], [1015]])
        self.assertEqual(
            [int(x[1]).bit_count() for x in z["late"]],
            [0, 0, 17, 0, 0, 34, 0, 33, 0, 33],
        )

    def test_communication(self):
        data = past(54, "countpeak")["results"]
        data.append(((1, 2), False, [], past(54, "shelter")["combined"]))
        I = list(map(tuple, past(54, "countsets")["obligations"]))
        hard = [list(combinations(games(), 2)).index(t) for t in I]
        gains = 0
        for k, clip, _, samples in data:
            for X, *cases in samples:
                for j, (W, mass, T, w, q) in enumerate(cases):
                    gains += W > w
                    self.assertLessEqual(q, mass)
                    self.assertEqual((mass - 1).bit_length(), W)
                    self.assertEqual(len({t[1] for t in T}), len(T))
                    self.assertTrue(check_length([t[2] for t in T]))
                    M = 0
                    for y, u, l, Z in T:
                        self.assertFalse(u & ~X)
                        self.assertTrue(check_length([t[0] for t in Z]))
                        clients = FULL
                        for D, (h, terms) in zip(losses(k), Z, strict=True):
                            self.assertTrue(check_length([t[2] for t in terms]))
                            m = 0
                            a = u & ~D if clip else u
                            for b, v, p, r in terms:
                                self.assertNotEqual(a, v)
                                self.assertFalse(v & (~X | D))
                                self.assertEqual(reply(a, v, j), r)
                                self.assertLessEqual(l + h + p + r, W)
                                truth = usable(a, v)
                                self.assertFalse(
                                    any(
                                        b >> i & 1 and not truth >> z & 1
                                        for i, z in enumerate(hard)
                                    )
                                )
                                m |= truth
                            clients &= m
                        self.assertFalse(
                            any(
                                y >> i & 1 and not clients >> z & 1
                                for i, z in enumerate(hard)
                            )
                        )
                        M |= clients
                    self.assertEqual(M, FULL)
        self.assertEqual(gains, 6)

    def test_global(self):
        H = past(54, "sixbits")
        self.assertEqual(len(H), 8)
        for X, j, n, z, D, M in H:
            self.assertEqual((n, z), (1, 4590))
            for d, e, (_, T) in zip(losses(1), D, M):
                ((u, v, L, r, N),) = T
                self.assertEqual(
                    (u, v, L, r + e, N),
                    (576, (319 if X == 1023 else 814) if d == 192 else 128, 0, 6, 153),
                )
                self.assertEqual(usable(u, v), FULL)
                self.assertFalse((u | v) & ~X)
                self.assertEqual(reply(u, v, j), r)

    def test_sharing(self):
        grouped = past(54, "sharecounts")
        K = past(54, "countsets")["input"][2]
        for k, c, X, F in grouped:
            if not c and X == 1023:
                self.assertEqual(
                    [x[0] for x in F], [2, 0, 0, 2] if k == 1 else [6, 2, 2, 6]
                )
                if k != 1:
                    self.assertEqual(
                        F[2][1], [[2, sum(1 << K.index([i, 135]) for i in [22, 48])]]
                    )
            for total, rows in F:
                mask = 0
                for a, m in rows:
                    mask |= m
                    self.assertTrue(
                        all(b == a or b & a != b or not n & m for b, n in rows)
                    )
                self.assertEqual(mask.bit_count(), total)
        for k, c, L in past(54, "latecounts")["prices"]:
            if k == 1 and not c:
                X, _, D = L[-1]
                self.assertEqual(X, 1023)
                self.assertTrue(all(t[0][0] == 0 for _, t in D))

    def test_feedback(self):
        d = past(54, "thirdcount")
        self.assertEqual(list(map(len, d["fixed"])), [124, 72])
        self.assertEqual(d["feedback"][0][:3], [3, 1, [16, 18]])
        Z = build()
        for h in (89, 137):
            S, _, cap, q, goals = Z[h]
            bins = {}
            for i, v in enumerate(S):
                if q >> i & 1:
                    b = v & 1
                    k = (b, (v & [16, 18][b]).bit_count())
                    bins[k] = bins.get(k, 0) | 1 << i
            for m in bins.values():
                # Independent finite closure of covers of size <= cap.
                R = {m}
                for _ in range(cap):
                    R = {r & ~g for r in R for g in goals if r & -r & g}
                    if 0 in R:
                        break
                self.assertIn(0, R)

    def test_literal_direct(self):
        for k, clip, P in past(54, "latecounts")["prices"]:
            for X, L, _ in P:
                if X not in (86, 762, 1015):
                    continue
                types = past(54, "latecounts")["types"]
                for j, (peak, fee, answers, W) in enumerate(L):
                    charges = []
                    response = 0
                    for t, (s, u, V) in zip(types, W):
                        self.assertFalse(u & ~X)
                        total = 0
                        for D, v in zip(losses(k), V, strict=True):
                            w = u & ~D if clip else u
                            self.assertFalse(t & ~usable(w, v))
                            self.assertFalse(v & (~X | D))
                            r = reply(w, v, j // 2)
                            total += r
                            z = (
                                20
                                if j % 2 == 0
                                else X.bit_count() + (X & ~D).bit_count()
                            )
                            charges.extend(
                                [z + (len(V) - 1).bit_length() + r] * t.bit_count()
                            )
                        self.assertEqual(total, s)
                        response += s * t.bit_count()
                    self.assertEqual(
                        [peak, fee, answers], [max(charges), sum(charges), response]
                    )

    def test_first_obligations(self):
        # A forced common mask on seven of the ten worst client pairs.
        K = past(54, "countsets")["input"][2]
        for pair in past(54, "countsets")["obligations"][:7]:
            j = K.index(pair)
            X = 447
            L = [
                u
                for u in subs(X)
                if all(
                    any(v != u and usable(u, v) >> j & 1 for v in subs(X & ~D))
                    for D in losses(1)
                )
            ]
            self.assertEqual(L, [447])
