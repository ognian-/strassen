"""Directly inspect paid vertices, omitted sensor ranks and agreed hidden assignments."""

from itertools import combinations, pairwise
from unittest import TestCase

from composition.sixty.glue import rank
from composition.sixty.seatcode import Board, masks
from composition.sixtytwo.issued_pairs import (
    additional,
    inspect,
    lift,
    read,
    signature,
    sphere,
    xors,
)


class Installation(TestCase):
    def test_release(self):
        D = read("issued_orbit", 64)
        self.assertEqual(
            [tuple(t["pair"]) for t in D], list(combinations(range(13), 2))
        )
        self.assertEqual(sum(r["completed"] for r in D), 30)
        for t in D:
            limits = [
                t["first"] * (t["first"] - 1) // 2,
                *[t[k] for k in ("visited", "cheap", "rank", "completed")],
            ]
            self.assertEqual(limits, sorted(limits, reverse=True))
            self.assertEqual(t["rank"] - sum(t["miss"]), t["completed"])
        G, _, _, _, E, _, _, _, z = sphere()
        data = read("issued_tail", 64)
        H = inspect(G, E, z)[0] + additional(G)
        self.assertEqual(len(data["data"]), 30)
        old = read("issued_reach", 63)
        S = []
        attained = read("issued_margin", 64)
        cut = read("issued_near", 64)
        self.assertEqual(cut["live"], [25, 28])
        self.assertTrue(
            all(v[-1] == [[0, 5, 12, None]] for v in cut["completion"]["check"])
        )
        self.assertTrue(all(Z == [[6, 32]] for i, j, Z in cut["types"]))

        for i, row in enumerate(data["data"]):
            a, b, u, v = row["changes"]
            W = old["prefix"].copy()
            for h, q in ((a, u), (b, v)):
                W[h] = lift(G, H[q // 16384], q % 16384)
            R = [signature(t, E) for t in W]
            S.append(xors(R))
            for j, k in combinations(range(1, 15), 2):
                if j not in G[k]:
                    self.assertEqual(rank([r & (z[j] | z[k]) for r in R]), 13)
            if i == attained["witness"]["row"]:
                self.assertEqual(attained["witness"]["prefix"], W)
            if data["witness"] and i == data["witness"]["row"]:
                self.assertEqual(data["witness"]["prefix"], W)
        for a, b, n, W in data["hidden"]:
            diff = S[a] ^ S[b]
            holes = [
                [j, k]
                for j, k in combinations(range(1, 15), 2)
                if j not in G[k] and (z[j] | z[k]) & diff
            ]
            self.assertEqual([len(holes), holes[:1]], [n, W])
        choices = [
            j for j, T in attained["check"] if len(T) == 35 and all(k[3] for k in T)
        ]
        self.assertEqual(len(choices), 11)
        diff = max(
            (len({S[h] & (z[i] | z[j]) for h in choices}), i, j)
            for i, j in combinations(range(1, 15), 2)
            if i not in G[j]
        )
        self.assertEqual(diff, (8, 10, 13))
        self.assertEqual(len({tuple(S[h] & q for q in z[1:]) for h in choices}), 9)
        for bill, X in [(392, old), (390, attained["witness"]), (388, data["witness"])]:
            if not X:
                continue
            self.assertEqual(
                [(i, j) for i, j, _ in X["tails"]], list(combinations(range(15), 2))
            )
            peak = 0
            for i, j, V in X["tails"]:
                Y = X["prefix"] + V
                peak = max(peak, sum(map(len, Y)))
                self.assertLessEqual(len(Y), 17)
                for W in Y:
                    self.assertFalse(set(W) & {i, j})
                    self.assertTrue(all(b in G[a] for a, b in pairwise(W + W[:1])))
                Q = [signature(w, E) & (z[i] | z[j]) for w in Y]
                for h in range(len(Q)):
                    self.assertEqual(rank(Q[:h] + Q[h + 1 :]), 14 if i in G[j] else 16)
            self.assertEqual(peak, bill)

    def test_seating(self):
        B = Board()
        original = read("issued_seat", 62)
        results = read("issued_seats", 64)
        self.assertEqual(results["warning"], read("issued_warning", 63))
        for name, result in zip(("old", "new"), results["seats"], strict=True):
            D = original[name]
            W = B.first.copy()
            for t, i in D["changes"]:
                W[t] = i
            n = result["family"][0]
            self.assertEqual(sum(v for key, v in result["hist"]), n * (n - 1) // 2)
            for tag, (edits, bill, stored) in result["witness"].items():
                union = [set() for _ in range(16)]
                for h, v, k in edits:
                    T = W.copy()
                    self.assertTrue((B.options[v] >> h) & 1)
                    self.assertNotEqual(T[v], h)
                    T[v] = h
                    self.assertLessEqual(k, result["bound"])
                    for i, r in enumerate(T):
                        union[r].add(i)
                R = [B.allowed(g) for g in union]
                self.assertEqual([list(t) if t else None for t in R], stored)
                if bill is not None:
                    fee = 0
                    for group in D["groups"]:
                        for c in range(6):
                            fee += B.index.count(c) * min(
                                sum(not R[i][c] & s for i in masks(group))
                                for s in (1, 2, 4)
                            )
                    self.assertEqual(fee, bill)
                    self.assertEqual(tag.startswith("fits"), bill <= result["bound"])
