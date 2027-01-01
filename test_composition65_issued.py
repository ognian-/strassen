"""Reissue actual paths through every hole and delete each report separately."""

from functools import reduce
from itertools import combinations, pairwise
from operator import or_
from unittest import TestCase

from composition.sixty.glue import rank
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
    def test_inventory(self):
        T = read("issued_third", 65)
        self.assertEqual(len(T["inventory"]), 330)
        self.assertEqual(sum(r[2] for r in T["inventory"]), 2044343)
        self.assertEqual(sum(len(r[3]) for r in T["inventory"]), 103)
        A = read("issued_cross", 65)
        V = read("issued_ports", 65)
        self.assertEqual([len(A["all"]), len(V["all"])], [124, 247])
        self.assertTrue(set(map(tuple, A["all"])) <= set(map(tuple, V["all"])))
        self.assertEqual(sum(max(0, w[-1] - 64) for w in V["work"]), 29329)
        control = read("issued_repair", 65)
        self.assertEqual([p for p, t in control["rows"]], V["all"])
        self.assertEqual(sum(not t for p, t in control["rows"]), 6)
        self.assertTrue(
            all(t and t[-1] == "excluded" for p, t in control["rows"] if p in A["all"])
        )
        self.assertEqual(len(control["winner"]["prefix"]), 13)

    def test_literal(self):
        G, _, _, _, E, _, _, _, z = sphere()
        H = inspect(G, E, z)[0] + additional(G)
        ref = read("issued_reach", 63)["prefix"]

        def replace(indices, vals):
            W = ref.copy()
            for i, t in zip(indices, vals, strict=True):
                W[i] = lift(G, H[t // 16384], t % 16384)
            return W

        def paths(W, i, j):
            for t in W:
                self.assertFalse(set(t) & {i, j})
                self.assertTrue(all(v in G[u] for u, v in pairwise([*t, t[0]])))
            return [signature(v, E) & (z[i] | z[j]) for v in W]

        def all_recover(V, i, j):
            self.assertLessEqual(len(V), 17)
            for s in range(len(V)):
                self.assertEqual(rank(V[:s] + V[s + 1 :]), 14 if i in G[j] else 16)

        win = read("issued_repair", 65)["winner"]
        W = replace(win["code"][:3], win["code"][3:])
        self.assertEqual(W, win["prefix"])
        self.assertEqual([i for i in range(13) if W[i] != ref[i]], [2, 10, 12])
        self.assertEqual([len(w) for w in W], [28] * 13)
        self.assertEqual(
            [(i, j) for i, j, R in win["tails"]], list(combinations(range(15), 2))
        )
        for i, j, R in win["tails"]:
            V = [*W, *R]
            self.assertLessEqual(sum(map(len, V)), 388)
            all_recover(paths(V, i, j), i, j)
        N = read("issued_notice", 65)
        controls = read("issued_tail", 64)["data"]
        S = []
        for a in N["choices"]:
            t = controls[a]["changes"]
            S.append([signature(v, E) for v in replace(t[:2], t[2:])])
        self.assertEqual(len({xors(v) & reduce(or_, z[1:]) for v in S}), 9)
        self.assertEqual(max(len(p["chosen"]) for p in N["rows"]), 8)
        for t in N["rows"]:
            i, j = t["pair"]
            A = t["chosen"]
            self.assertEqual(reduce(or_, (a for a, V in A)), 2047)
            if i not in G[j]:
                self.assertEqual(len(A), len({xors(v) & (z[i] | z[j]) for v in S}))
            for a, V in A:
                self.assertLessEqual(sum(map(len, V)), 26)
                Y = paths(V, i, j)
                for k in range(11):
                    if a >> k & 1:
                        all_recover([*(v & (z[i] | z[j]) for v in S[k]), *Y], i, j)

    def test_seats(self):
        from composition.sixty.seatcode import Board, masks

        B = Board()
        W = read("issued_seating", 65)
        self.assertEqual(W["warning"], read("issued_warning", 63))
        old = read("issued_seat", 62)
        for entry, key in zip(W["seats"], ("old", "new"), strict=True):
            H = [tuple(masks(v)) for v in old[key]["groups"]]
            self.assertEqual(sum(n for n, *_ in entry["groups"]), entry["edits"])
            for n, P, q, V in entry["groups"]:
                c = iter(V)
                cost = 0
                for j in range(6):
                    for g in H:
                        y = next(c)
                        cost += B.index.count(j) * sum(not P[i][j] & y for i in g)
                self.assertEqual(cost, q)
                self.assertLessEqual(q, entry["fee"])
        for n, V in W["codes"]:
            self.assertEqual(len(set(V)), len(V))
            self.assertTrue(max(V) < 1 << n)
            self.assertTrue(
                all((u ^ v).bit_count() >= 3 for u, v in combinations(V, 2))
            )
