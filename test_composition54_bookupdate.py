"""Independent set-union checks of pilot continuation classes."""

import json
from collections import Counter
from itertools import combinations
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._bookupdate import Group, column_masks, optimize
from composition.liv_pilot.bytebook import pieces, records


def subsets(C):
    for k in range(len(C) + 1):
        yield from combinations(C, k)


def invoice(C, S):
    J = {x + d for x in S for d in (-1, 0, 1)}
    inside = len(J.intersection(C))
    return (
        2 * len(C) - 8 * len(S) + 6 * len(J) - 2 * inside,
        2 * len(C) + 4 * len(S) - 2 * inside,
    )


class TestBookUpdate(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = [
            Group.make(C) for C in pieces([x for x, _ in records() if x < 65536])
        ]
        cls.d = json.loads((ARCHIVE / "bookupdate.json").read_text())

    def test_sweep(self):
        for C in subsets(range(2, 10)):
            if not C:
                continue
            table = {S: invoice(C, S) for S in subsets(C)}
            u, masks = optimize(C)
            self.assertEqual(u, max(t for t, _ in table.values()))
            plans = {tuple(x for x in C if z >> (x - C[0] + 1) & 1) for z in masks}
            self.assertEqual(plans, {S for S, (t, _) in table.items() if t == u})
            for force in (None, *C):
                ref = {}
                for S, (t, w) in table.items():
                    if force is None or force in S:
                        ref[w] = max(ref.get(w, t), t)
                self.assertEqual(
                    ref, {w: t for w, (t, _) in optimize(C, True, force).items()}
                )

    def test_rewrites(self):
        groups = {str(C.sites[0]): C for C in self.groups}
        for key, patch in self.d["changes"].items():
            x = int(key)
            loss = delta = 0
            for name, S in patch.items():
                C = groups[name]
                self.assertTrue(set(S).issubset(C.sites))
                u, s = invoice(C.sites, S)
                loss += C.score - u
                delta += s - C.load
                if x in C.sites:
                    self.assertIn(x, S)
                    self.assertTrue(all(x not in C.lengths(z) for z in C.plans))
                    if x in self.d["nonlocal"]:
                        self.assertTrue(
                            all(
                                invoice(C.sites, T) != (C.score - 6, C.load)
                                for T in subsets(C.sites)
                                if x in T
                            )
                        )
            self.assertIn(x, {v for S in patch.values() for v in S})
            self.assertEqual((loss, delta), (6, 0))
        self.assertEqual(len(self.d["changes"]), 99)
        self.assertEqual(len(self.d["nonlocal"]), 10)
        self.assertEqual(
            len({tuple(self.d["changes"][str(x)]["2"]) for x in self.d["nonlocal"]}), 1
        )

    def test_menus(self):
        d = self.d["all"]
        counts = Counter()
        for C in self.groups:
            if len(C.plans) == 1:
                counts[1] += 1
                continue
            miss = [C.obligations(z) for z in C.plans]
            cols = column_masks(miss)
            total = 0
            for i, z in enumerate(miss):
                # Superset of the served requests, checked without clique search.
                accepts = (1 << len(miss)) - 1
                for x, L in cols.items():
                    if not (z >> x) & 1:
                        accepts &= L
                self.assertTrue((accepts >> i) & 1)
                total += accepts.bit_count() == 1
            counts[total] += 1
            maximums = {
                sum(1 << (x - C.start) for x in S) for S in d["menu"][str(C.sites[0])]
            }
            self.assertTrue(maximums.issubset(C.plans))
            for x, L in cols.items():
                self.assertTrue(
                    any(z in maximums and (L >> i) & 1 for i, z in enumerate(C.plans))
                )
                self.assertEqual(
                    d["partial"][str(C.start + x)],
                    L.bit_count() * d["patterns"] // len(miss),
                )
        self.assertEqual(
            dict(counts), {int(k): v for k, v in d["maximal_local_counts"].items()}
        )
        self.assertEqual(d["maximal_simultaneous"][1], 143)

    def test_three_requests(self):
        C = [258, 259, 261, 262]
        scores = {S: invoice(C, S) for S in subsets(C)}
        best = max(scores.values())
        obligations = []
        for S, (u, s) in scores.items():
            if (u, s) == best:
                J = {x + d for x in S for d in (-1, 0, 1)}
                obligations.append(
                    tuple(
                        x
                        for x in (257, 260, 262)
                        if (x == 262 and x in S) or (x != 262 and x in J)
                    )
                )
        self.assertEqual(set(obligations), set(combinations((257, 260, 262), 2)))
