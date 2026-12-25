"""Literal held-order, stopping and disclosure checks on the two-loss experiment."""

from functools import cache
from itertools import combinations
from unittest import TestCase

from composition.fiftyfour._pack import Price, literal, pools
from composition.fiftyfour._packtrees import replay
from composition.fiftyfour.common import past
from composition.fiftyfour.midpoints import color, standard


def literal_tree(n, kind):
    E = list(combinations(range(n), 2))

    @cache
    def opt(U):
        if len({color(n, *E[i], kind) for i in U}) == 1:
            return [(0, 0)]
        bank = {}
        for j in range(n):
            K = frozenset(i for i in U if j in E[i])
            if not K or K == U:
                continue
            for a, x in opt(K):
                for b, y in opt(U - K):
                    h = 1 + max(x, y)
                    bank[h] = min(bank.get(h, 10**9), a + b + len(U))
        return [(c, h) for h, c in bank.items()]

    L = opt(frozenset(range(len(E))))
    return *min(L), *min(L, key=lambda k: k[::-1])


class TestPacking(TestCase):
    def test_literals(self):
        for t in (2, 5):
            B = Price(5, t, pools(5))
            for j, E in enumerate(B.E):
                for i, O in enumerate(B.P.tolist()):
                    self.assertEqual(
                        B.by[j, i], sum(sum(literal(g, E, O, t)) for g in B.G)
                    )

    def test_midpoints(self):
        for n in range(2, 10):
            for kind in ("pair", "line", "cycle"):
                self.assertEqual(standard(n, kind), literal_tree(n, kind))

    def test_exact(self):
        for row in past(54, "ordercodes"):
            n, t, _ = row["size"]
            data = row["witness"]
            s = [u[-1] for u in data]
            self.assertFalse(
                any(
                    x.startswith(y)
                    for i, x in enumerate(s)
                    for j, y in enumerate(s)
                    if i != j
                )
            )
            self.assertEqual(
                sum(u[-2].bit_count() * len(u[-1]) for u in data), row["send"][0]
            )
            total = sent = 0
            E = list(combinations(range(n), 2))
            G = pools(n)
            for i, e in enumerate(E):
                (a,) = [j for j, u in enumerate(data) if u[-2] >> i & 1]
                v = row["tree"]
                while type(v) is list:
                    v = v[1] if v[0] in e else v[2]
                for h in (a, v):
                    self.assertTrue(data[h][0] >> i & 1)
                sent += sum(sum(literal(g, e, data[a][2], t)) for g in G)
                total += sum(sum(literal(g, e, data[v][2], t)) for g in G)
            self.assertEqual((total, sent), (row["pair"],) * 2)

    def test_pool_exceptions(self):
        for row in past(54, "pooltags"):
            n = row["n"]
            B = Price(n, 2, pools(n))
            basis = row["ids"]
            self.assertEqual(len(row["disjoint_witness"]), [1, 3][n == 9])
            masks = {tuple(z[0]): i for i, z in enumerate(row["pairs"])}
            service = 0
            for i, e in enumerate(B.E):
                if e not in masks:
                    service += int(B.by[i].min())
                    continue
                for j, g in enumerate(B.G):
                    h = basis.index(j) if j in basis else len(basis)
                    (a,) = [L[masks[e]] for k, L in row["masks"] if k >> h & 1]
                    service += sum(literal(g, e, a, 2))
            self.assertEqual(service, B.oracle)
            self.assertEqual(
                row["minimum_exceptions"],
                [[5, 74], [74, 88]] if n == 5 else [[2, 41, 49]],
            )

    def test_transfers(self):
        L = past(54, "poolorders")
        self.assertEqual(len(L), 80)
        for row in L:
            if row["t"] != 5 or row["n"] > 7:
                continue
            n = row["n"]
            B = Price(n, 5, pools(n, row["seed"], row["edit"]))
            for mode, T, f in zip(
                ("line", "cycle", "scan"), row["orders"][1:], row["refit"][-1]
            ):
                z, x, d, _ = replay(B, mode, T)
                self.assertEqual([z + x + f[2], z, x, d], [*f[:2], *f[3:]])
