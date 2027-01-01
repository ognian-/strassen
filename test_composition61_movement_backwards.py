"""Last departures, private replacements and adversarial seller tests."""

from unittest import TestCase

from composition.sixtyone import movement_backwards as p


class TestReturns(TestCase):
    def test_chain(self):
        p0, plans = p.sources()
        evidence = p.read("movement_backwards", 61)
        for t, row in zip(plans, evidence["owner"], strict=True):
            b = p.Routes(p0, t)
            P, _, T = p.supplies(b)
            for side, cut in zip(
                row["sides"], [[c] for c in p.CUTS] + [p.FORK], strict=True
            ):
                S = set(side)
                self.assertEqual(
                    set(map(frozenset, cut)),
                    {frozenset(x) for x in P + T if x & S and x - S},
                )
                self.assertFalse(S & set.union(*P[79:]))
            for v, c in [(84, 75), (184, 32), (106, 54), (172, 54)]:
                self.assertEqual([x for x in P + T if v in x], [P[c], {v}])
            self.assertEqual(
                min(value for _, _, cases in row["cases"] for *_, value in cases), 128
            )

    def test_charge(self):
        for b, m, x in [(1, 1, 1), (1, 2, 1), (1, 2, 0), (2, 2, 1)]:
            for end, n in [(170, 108), (214, 112)]:
                a = p.ledger(n, end, b, m, x)
                self.assertEqual(a[3][8], 4 - (m - 1 if b == 1 else 0))
                self.assertEqual(
                    a[-1],
                    128
                    if (b, m, x, end) == (1, 1, 1, 170)
                    else 132
                    if b == 2 and end == 214
                    else 130,
                )

    def test_thresholds(self):
        r = p.read("movement_backwards", 61)["sellers"]
        for m, d in [("flip", 0), ("move", 7), ("move", 10)]:
            hit = next(row for when, row in r[m] if d == when)
            self.assertEqual(hit[:3], [82, 84, 82])
            self.assertEqual(hit[4], 84)
            self.assertEqual([t for t, z in hit[-1]], [[8, 9], [13, 14]])
            for (a, b), decision in hit[-1]:
                self.assertEqual(len(set(decision)), 2)
                self.assertEqual(decision[0] == decision[1], a == 8 and m == "move")
        sellers = p.read("movement_return", 60)["sellers"]
        self.assertEqual(r["fixed"][0][1][:3], [77, 84, 77])
        self.assertEqual(
            r["fixed"][0][1][6],
            [max(a[0], b[0]) for j, a, b in sellers["prices"][0]["bits"]],
        )

    def test_bit(self):
        sets = [set(S) for S in p.SETS]
        for mode, d in [("flip", 0), ("move", 7)]:
            a = p.prices()
            safe = []
            for i, S in enumerate(sets):

                def ok(T, S=S, mode=mode):
                    if mode == "flip":
                        return len(S ^ T) <= 1
                    return len(S ^ T) <= 2 and len(S) == len(T)

                slots = [j for j, T in enumerate(sets) if ok(T)]
                safe.append(
                    {
                        k
                        for k in range(16)
                        if (not d or max(a[i, :d, k]) <= 82)
                        and a[slots, d:, k].max() <= 82
                    }
                )
                check = bool(S & {8, 9}) if mode == "flip" else {8, 9} <= S
                self.assertIn(3 if check else 7, safe[-1])
            for j in range(16):
                self.assertFalse(
                    all(
                        set.intersection(
                            *(
                                q
                                for q, S in zip(safe, sets, strict=True)
                                if (j in S) == t
                            )
                        )
                        for t in range(2)
                    )
                )
