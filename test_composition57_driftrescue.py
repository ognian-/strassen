import unittest
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations

from composition.fiftyfour._walkmenus import ids, mask
from composition.fiftyseven import driftrescue as d
from composition.fiftyseven import jointorders as j
from composition.fiftyseven import rescueorder as r
from composition.fortyseven.common import past
from composition.liv_pilot.punctures import conjugacy, reduce_word


class Rescue(unittest.TestCase):
    def test_exact_panels(self):
        D = past(57, "driftrescue")
        for axis in ("imaginary", "best"):
            for name in ("based", "free"):
                for row in D[axis][name]:
                    self.assertEqual(row["fixed"][:2], row["without"][:2])
                    self.assertTrue(
                        all(x & row["fixed"][2] for x in row["without_masks"])
                    )
                    self.assertTrue(
                        all(x & row["without"][2] for x in row["before_masks"])
                    )
        self.assertEqual(
            [x["fixed"][0] for x in D["best"]["free"]], [3, 5, 5, 5, 5, 6, 6]
        )
        self.assertEqual(d.critical((-6, 3), (0, 6)), (Q(1, 4), Q(9, 16)))
        self.assertEqual(d.critical((-4, 3), (-1, 3)), (0, Q(3, 2)))
        self.assertEqual(d.critical((6, 3), (12, 6)), (Q(1, 36), 3))

    def test_distinct_optima(self):
        # Exhaustively rank every coverage instance on three binary questions.
        for m in range(1 << 7):
            constraints = [j + 1 for j in range(7) if m >> j & 1]
            allowed = [v for v in range(8) if all(x & v for x in constraints)]
            k = min(v.bit_count() for v in allowed)
            best = [v for v in allowed if v.bit_count() == k]
            self.assertEqual(d.solve(constraints), (k, len(best), min(best)))

    def test_installed_prices(self):
        T = past(57, "rescueorder")
        C = past(57, "driftrescue")
        for name in T:
            for row in T[name]:
                i = int(row["axis"] == "best")
                w = next(
                    D for D in C[row["axis"]][name] if Q(D["tan2"]) == Q(row["tan2"])
                )
                self.assertEqual(max(t[1] for t in w["reported"]), row["binary"])
                self.assertEqual(row["binary"], row["broad"])
                self.assertEqual(
                    row["messages"], 1680 * (23 + row["binary"]) + row["hits"]
                )
                H = [(Q(u), a, b, q) for u, a, b, q in row["joint"]]
                self.assertEqual(j.hull([(a, b, q) for u, a, b, q in H]), H)
                self.assertEqual(j.value(H, 0), row["late"] + 3360)
                self.assertEqual(j.value(H, 1024), row["fixed"])
                lo, hi = map(Q, row["activation"])
                if lo < hi:
                    mid = (lo + hi) / 2
                    self.assertLess(
                        j.value(H, mid),
                        min(row["fixed"], row["late"] + mid * row["site_volume"]),
                    )
                elif name == "free" and i:
                    self.assertEqual(row["tan2"], "0")

    def test_all_losses(self):
        # Actual ray strings under every reported cell, independently of
        # collapsing faces. Check all old menu assignments with the issued dates.
        R, I, W = j.data()
        D = past(57, "rescueorder")
        tables = defaultdict(list)
        for i, z in enumerate(R):
            tables[z["edge"]].append(i)
        for mode, free in [("based", False), ("free", True)]:
            U = past(55, "motionsummary")[mode]["menus"]
            views = list(r.pairs(R, W, I, free, U))
            labels = {tuple(tuple(w) for w in L): k for k, L, t, p in views}
            for L in tables.values():
                unequal = [
                    (a, b)
                    for a, b in combinations(L, 2)
                    if not free or R[a]["free"] != R[b]["free"]
                ]
                if not unequal:
                    continue
                k = labels[tuple(tuple(W[i]) for i in L)]
                for h in ids(I):
                    active = mask(U[k]) & ~(1 << (h - 1))
                    codes = {}
                    for i in L:
                        sub = (v for v in W[i] if active >> (abs(v) - 1) & 1)
                        codes[i] = conjugacy(sub) if free else reduce_word(sub)
                    for a, b in unequal:
                        if codes[a] != codes[b]:
                            continue
                        critical = d.critical(R[a]["period"][1], R[b]["period"][1])
                        questions = d.date_mask(R[a]["word"]) ^ d.date_mask(
                            R[b]["word"]
                        )
                        for row in D[mode]:
                            dates = next(q for g, _, _, q in row["dates"] if g == h)
                            self.assertTrue(
                                dates & questions
                                or critical[int(row["axis"] == "best")] > Q(row["tan2"])
                            )


if __name__ == "__main__":
    unittest.main()
