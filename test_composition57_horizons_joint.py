"""Independent paired acquisitions on the six-turn menus, with two losses."""

import json
from itertools import combinations, combinations_with_replacement
from unittest import TestCase

from composition.fiftyseven.horizons_geometry import BASE
from composition.fiftyseven.jointloss import replay
from composition.fiftyseven.sixturns import loops, permuting, record
from composition.fiftyseven.turnjoint import chain, equalities, labels, state


def menus(clauses):
    def at(p):
        return frozenset(sum(1 << j for j in p[:i]) for i in range(1, 5))

    home = tuple(range(5))
    queue = {(home, at(home))}
    seen = set()
    for n in range(9):
        nxt = set()
        for p, U in queue:
            if p == home and U not in seen:
                seen.add(U)
                if all(any(v >> z & 1 for z in U) for v in clauses):
                    yield n, sorted(U)
            for i in range(4):
                q = p[:i] + (p[i + 1], p[i]) + p[i + 2 :]
                if sum(a > b for a, b in combinations(q, 2)) <= 7 - n:
                    nxt.add((q, U | at(q)))
        queue = nxt


def survivors(clauses, n, U):
    # At most two links can contribute at most two above the singleton
    # distance. The binary cut bound is unchanged even on those records.
    rows = {sum(1 << j for j, z in enumerate(U) if c >> z & 1) for c in clauses}
    cuts = {
        sum(1 << j for j, z in enumerate(U) if (z >> i ^ z >> k) & 1)
        for i, k in combinations(range(5), 2)
    }
    checks = [[] for _ in U]
    for family, bound in ((rows, 1), (cuts, 3)):
        for mask in family:
            assert mask
            checks[mask.bit_length() - 1].append((mask, bound))

    def search(q, spare):
        i = len(q)
        if i == len(U):
            if not spare:
                yield q
            return
        lo = 0
        for c, d in checks[i]:
            lo = max(lo, d - sum(v for j, v in enumerate(q) if c >> j & 1))
        for x in range(lo, spare + 1):
            yield from search(q + [x], spare - x)

    yield from search([], 14 - n)


class Joint(TestCase):
    def test_paired(self):
        P, X = loops(6)
        _, S = state(5)
        U = permuting(5)
        path = [(0, 9), (0, 4), (0, 4), (8, 4), (8, 4), (12, 4), (12, 4)]
        H = labels([record(P, u) for u in X if 2 * u[0] < P], U, 5)
        self.assertEqual(replay(H, S, path, True, 14, 2, 1), [28, 6])
        H = labels([record(P, u) for u in X], U, 5)
        E = {}
        for i, p in enumerate(U):
            layout = chain(p)[:4]
            for k in range(1, 16):
                columns = tuple(x for j, x in enumerate(layout) if k >> j & 1)
                vals = equalities([H[k][0][q] for q in S[i]])
                self.assertEqual(E.setdefault(columns, vals), vals)
        tables = json.loads((BASE / "sixturns.json").read_text())
        clauses = next(
            v["separation"][1][0][-1] for v in tables if v["n"] == 6 and not v["mark"]
        )
        counts = [0] * 9
        pairwins = triples = 0
        for n, M in menus(clauses):
            for q in survivors(clauses, n, M):
                counts[n] += 1
                c0 = (1 << 7140) - 1
                c1 = c2 = 0
                stock = {z: v for z, v in zip(M, q, strict=True) if v}
                for z, v in stock.items():
                    for _ in range(v):
                        h = E[z,]
                        c0, c1, c2 = c0 & h, (c1 & h) | (c0 & ~h), (c2 & h) | (c1 & ~h)
                self.assertFalse(c0)
                bonus = {
                    (a, b): E[a,] & E[b,] & ~E[a, b]
                    for a, b in combinations(stock, 2)
                    if a & b == a
                }
                for F in bonus.values():
                    self.assertTrue(c1 or c2 & ~F)
                for ((a, b), F), ((c, d), G) in combinations_with_replacement(
                    bonus.items(), 2
                ):
                    if c1 & ~(F & G) or c2 & ~(F | G):
                        continue
                    if any(stock[z] < 2 for z in {a, b} & {c, d}):
                        continue
                    pairwins += 1
                for a, b, c in combinations(stock, 3):
                    if a & b != a or b & c != b:
                        continue
                    F, G, J = bonus[a, b], bonus[b, c], bonus[a, c]
                    both = F & G & J
                    some = F | G | J | (E[a,] & E[b,] & E[c,] & ~E[a, b, c])
                    if not (c1 & ~both or c2 & ~some):
                        triples += 1
        self.assertEqual((counts[6], counts[8], sum(counts)), (773, 8, 781))
        self.assertEqual((pairwins, triples), (0, 0))
