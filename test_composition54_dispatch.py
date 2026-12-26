"""Replay both profitable and adverse errors, independently of the archived optimizers."""

from collections import Counter
from itertools import combinations
from random import Random
from unittest import TestCase

from composition.fiftyfour._armbook import Repairs, sources
from composition.fiftyfour._armdamage import losses
from composition.fiftyfour._armquote import Quote
from composition.fiftyfour._dispatch import ARMS, Station
from composition.fiftyfour.common import past


class Dispatch(TestCase):
    def test_literal_projection(self):
        p = Station()
        self.assertEqual(len(p.equality), 760)
        rng = Random(5416)
        for i in range(13):
            K = frozenset(
                v
                for k in ARMS
                for v in rng.sample([u for u in p.parts if u[0] == k], 1 + (k == 4))
            )
            Y = frozenset(r for r in sorted(p.active(K)) if rng.randrange(3))
            self.assertEqual(p.audit(K, Y), p.cost(Y))
            self.assertLessEqual(p.cost(p.active(K)), p.cost(Y))
        Q = past(54, "armterms")["triple"][1]
        self.assertEqual([1037 - r[1] for r in Q], [0, 0, 0, 3, 0, 3, 4, 7])

    def test_protection(self):
        p = Station()
        B = past(54, "armlimits")
        self.assertEqual(B["robust"][0], [1018, 2**20])
        self.assertEqual(sum(r[2] for r in B["groups"]), 3061275)
        self.assertEqual(sum(r[2] for r in B["settings"]), 20729964401191718182400)
        self.assertEqual(
            [n for b, n, *_ in B["protected"][:9]], [40, 34, 30, 24, 23, 22, 12, 12, 0]
        )
        for g in [(4, 243), (16, 199), (64, 245)]:
            active = sorted(p.incoming[g])
            terms = [S for Q, S, v in p.terms if Q == {g}]
            G = [sum(1 << j for j, r in enumerate(active) if r in S) for S in terms]
            credit = [sum(h & m == h for h in G) for m in range(1 << len(active))]
            exact = Counter()
            for h, n in enumerate(credit):
                worst = n - min(credit[h & ~(1 << i)] for i in range(len(active)))
                exact[n, worst] += 1
            self.assertEqual(exact, losses(p, [g])[0])

    def test_all_live_shifts(self):
        D = past(54, "armchoices")
        masks = [sum(1 << j for j in v) for v in D["masks"]]
        for J in D["families"]:
            for a, b in combinations(J, 2):
                self.assertNotIn(masks[a] & masks[b], (masks[a], masks[b]))
        T = past(54, "armfaults")
        self.assertEqual(len(D["families"]), 1479)
        self.assertEqual(sum(len(R) - 1 for I, R in D["sources"]), 1050)
        for i, (I, R) in enumerate(D["sources"]):
            for f in [0, 1]:
                for b, A in enumerate(T["sources"][i][f]):
                    for r in R:
                        g = D["families"][D["ladders"][r[1 + f]][b]]
                        if A is None:
                            self.assertFalse(g)
                        else:
                            d, up, down = A
                            self.assertEqual(
                                min(masks[k].bit_count() for k in g),
                                d + (r[0] in T["sets"][up]) - (r[0] in T["sets"][down]),
                            )
        B = past(54, "armcheck")
        self.assertEqual(B["distinct"], 76350)
        self.assertEqual([n for t, n, r in B["physical"][0]], [1215, 94, 31])

    def test_dormant(self):
        p = Repairs()
        B = past(54, "dormant")
        self.assertEqual(sum(n for k, n, U, V in B["sources"]), 22562)
        for i, j in [
            (0, 243),
            (0, 193),
            (2, 193),
            (16, 243),
            (16, 48),
            (16, 386),
            (18, 183),
        ]:
            I = sources()[i]
            q = p.p.incoming[4, j][0]
            e = p.id[q].bit_length() - 1
            a, w, Y, _ = p.source(I)
            Z = p.book(a, w, Y)
            M = p.inactive(I, e)
            for f in (0, 1):
                (k,) = [z for z, R in B["sources"][i][2 + f] if e in R]
                for H, J, d in zip(Z[f], M[f], B["deltas"][k], strict=True):
                    self.assertEqual(bool(H), bool(J))
                    if H:
                        self.assertEqual(
                            min(map(int.bit_count, J)), min(map(int.bit_count, H)) + d
                        )

    def test_target_prices(self):
        p = Repairs()
        M = past(54, "armchoices")
        q = Quote(p, M)
        G = past(54, "armquotes")
        for t, b in [("319", 1010), ("199", 1011), ("empty", 1012), ("both", 1019)]:
            for f in [0, 1]:
                A = G["groups"][t][b - 1010][f]
                for cost, price, k, j, T in A:
                    Y = sum(1 << x for x in G["targets"][j])
                    self.assertEqual(q.audit(t, f, b, Y), T)
                    self.assertEqual(p.p.cost(p.unpack(Y)), price)
        self.assertEqual([r[0] for r in G["groups"]["empty"][2][1]], [19, 6, 7])
        B = past(54, "armmenus")
        for f, v in enumerate(B["menus"]):
            H = v["regret_at_one"]
            self.assertEqual(
                [row[:2] for row in H],
                [[0, 38 + 32 * f], [1, 4], [2, 2], [5 + 2 * f, 1]],
            )
