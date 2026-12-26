"""Independent physical and arithmetic controls for the priority and deletion results."""

from itertools import combinations
from math import perm
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.priorityclauses import both, either, expand, minimal
from composition.fiftythree._priority import assemble


def graph(letters):
    G, B, _, _, _, K, _ = assemble()
    V = [v for b in B for v in b]
    names = {u: i for i, u in enumerate(V)}
    R = [sum(1 << names[v] for v in G[u]) | (1 << i) for i, u in enumerate(V)]
    rules = []
    for k, m in sorted(set(letters)):
        order = [
            names[v]
            for j in K[k]
            for v in sorted(B[j], key=lambda v, m=m: (v[0] != m, v[0]))
        ]
        lower = 0
        row = []
        for i in order:
            row.append((i, lower))
            lower |= 1 << i
        rules.append(row[::-1])
    while True:
        before = R.copy()
        for row in rules:
            for i, mask in row:
                todo = near = R[i] & mask
                while todo:
                    R[(todo & -todo).bit_length() - 1] |= near
                    todo &= todo - 1
        if before == R:
            return R


def count(R):
    return (sum(x.bit_count() for x in R) - len(R)) // 2


class PriorityCosts(TestCase):
    def test_clauses(self):
        for a, b in [((3, 5), (2, 9)), ((), (0,)), ((0,), (5, 6))]:
            for s in range(16):

                def holds(t, s=s):
                    return all(c & s for c in t)

                self.assertEqual(holds(both(a, b)), holds(a) and holds(b))
                self.assertEqual(holds(either(a, b)), holds(a) or holds(b))
        self.assertEqual(minimal({3, 6, 7, 12}), (3, 6, 12))

    def test_physical(self):
        archive = past(54, "priorityclauses")
        P = past(54, "binaryswap")["mid"]
        _, word, d, x, y = P["threshold"]
        self.assertEqual((d, x, y), (5, 33106, 33124))
        curves = [
            list(zip(word, s, strict=True)) for s in ([2] * 8 + [53], [53] + [2] * 8)
        ]
        self.assertEqual([count(graph(q)) for q in curves], [x, y])
        R = graph([(34, 15), (35, 53)])
        S = graph([(34, 53), (35, 15)])
        self.assertNotEqual(R, S)
        self.assertEqual(count(R), count(S))
        u = sum(1 << (74 * i + archive["marks"].index([m])) for i, m in set(curves[0]))
        hits = [bool(u & expand(c, 74)) for c in archive["parts"]]
        functions = [all(hits[j] for j in f) for f in archive["functions"]]
        self.assertEqual(41041 - sum(not functions[h] for h in archive["pairs"]), x)
        a = [(0, 4), (0, 53)]
        b = [(0, 4), (1, 53)]
        self.assertEqual(graph(a), graph(b))
        self.assertNotEqual(count(graph([*a, (16, 2)])), count(graph([*b, (16, 2)])))

    def test_classes(self):
        P = past(54, "pathmemory")
        Q = past(54, "swaphistories")
        V = past(54, "pathaudit")
        for rule, b in P.items():
            n = b["joins"]
            self.assertEqual(sum(f for j, f in b["reach"]), n)
            self.assertEqual(V[rule]["edgeChecks"], 38592 * n)
            self.assertEqual(Q[rule]["classes"]["size"], n - 1)
            for key in ("graphs", "counts"):
                self.assertEqual(b[key]["classes"][-1], [n, 0, 1])
                self.assertEqual(b[key]["classes"][0][0], Q[rule][key]["size"] + 1)
        self.assertEqual(Q["mid"]["graphs"]["costs"][-1], [70, 46])

    def test_lengths(self):
        P = past(54, "pairaccess")["mid"]
        for label, target in (("change", 8), ("permute", 6)):
            b = P[label]
            self.assertEqual(b["first"][:3], [5, target, target])
            self.assertEqual(sum(a**9 * k for a, k in b["powers"]), b["total"])
        for rule, b in past(54, "binaryswap").items():
            self.assertEqual(b["lengths"][-1][:2], [8, 2754])
            self.assertEqual(
                len(b["failures"][0]["swap"]), 178 if rule == "first" else 335
            )
            for n, _, a, g, c, u, v, w in b["lengths"][2:]:
                self.assertEqual(
                    (a, u),
                    tuple(
                        sum(t**n * f for t, f in P[j]["powers"])
                        for j in ("change", "permute")
                    ),
                )
                self.assertEqual((g, c, v, w), (a, a, u, u))

    def test_named_removal(self):
        P = past(54, "withdrawals")
        Q = past(54, "essentialslots")
        for k, b in P.items():
            t = Q["modes"][k]["tail"]
            self.assertEqual(
                sum(x * perm(9, j) for j, x in enumerate(t)), b["sizes"][-1][2]
            )
            self.assertEqual(b["sizes"][1][2], b["sizes"][0][2] ** 2)
            self.assertEqual(b["steps"][-1][1], 0)
            for v in b["immediate"].values():
                self.assertLess(v[1], b["sizes"][-1][2])
        self.assertEqual(P["mid"]["sizes"][-1][2], 6526532339)
        self.assertGreater(min(Q["recentMinusFirst"]), 0)
        for k in ("recent", "first"):
            self.assertEqual(Q["modes"][k]["used"], [2, 4, 5, 6, 7, 8])
            self.assertEqual(
                [s for s, n in Q["modes"][k]["smallestSets"]],
                list(map(list, combinations([2, 4, 5, 6, 7, 8], 2))),
            )
