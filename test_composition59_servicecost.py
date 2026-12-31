"""Small independent checks on the calibration, assignment and timing witnesses."""

import unittest
from itertools import combinations

from composition.fiftyseven.rightsets import read


class ServiceCosts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = read("servicecost", 59)

    def test_calendar(self):
        from composition.fiftysix.causalbill import bill

        notes = self.report["execution"]
        self.assertEqual(
            [(t[2], t[0]) for t in notes["by_last"]], [(122, 389), (114, 444)]
        )
        for end, _, cost, w, _, moved in notes["by_last"]:
            replay = bill(3, w, 0, 2)
            self.assertEqual(max(t[2] for t in replay), 8)
            self.assertEqual(max(t[4] for t in replay), 444)
            for d, bound in ((11, cost), (18, end)):
                self.assertEqual(max(t[4] for t in replay if t[0] == d), bound)
            for i, j, v in moved:
                self.assertTrue(
                    i < j and all((v ^ w[d - 6]).bit_count() <= 1 for d in (i, j))
                )
        words = notes["permanent"][0]
        self.assertEqual(len(words), 13)
        self.assertGreaterEqual((words[-2] ^ words[-1]).bit_count(), 3)
        self.assertGreaterEqual(
            min((a ^ b).bit_count() for a, b in combinations(words, 2)), 2
        )

    def test_services(self):
        box = self.report["witness"]
        self.assertEqual(len(box["clients"]), 21)
        self.assertEqual(len(box["sites"]), 33)
        for h, site, old, top, fit, missing, policies in box["sites"]:
            self.assertTrue(all(x in top for x in fit))
            self.assertEqual(len(fit), len(policies))
            if fit:
                for k in range(len(fit)):
                    self.assertFalse(
                        any(
                            all(any(x >> j & 1 for x in v) for j in range(21))
                            for v in combinations(top, k)
                        )
                    )
                self.assertTrue(all(any(x >> j & 1 for x in fit) for j in range(21)))
                self.assertLessEqual(len(fit), old)
            else:
                self.assertGreater(missing, 0)
            if site == 6 and h == 3:
                self.assertEqual((len(fit), old), (2, 3))

    def test_locks(self):
        x = self.report["steering"]
        self.assertEqual(len(x["profiles"]), 7)
        for name, plans in x["profiles"]:
            self.assertTrue(all(peak <= 5 for changing, fee, peak, costs in plans))
            self.assertTrue(
                all(not costs["expiry"] for _, fee, _, costs in plans if fee >= 0)
            )
        start = x["profiles"][0][1]
        self.assertEqual(start[0][-1]["expiry"], 144)
        self.assertEqual(start[0][-1]["excess"], 432)

    def test_paid_first_tick(self):
        from collections import Counter

        from composition.fiftyseven.rightsets import read
        from composition.fiftysix.swapsafe import buy, serve

        schedules = read("swapstreams")
        earlier = read("rightsets", 58)["steering"]["replays"]
        for (name, _, events, orders, ids), (key, prior) in zip(
            schedules, earlier, strict=True
        ):
            self.assertEqual(name, key)
            counts = Counter(ids)
            successful = total = 0
            for i, order in enumerate(orders):
                pair = None
                A = 5
                called = False
                for idx in order:
                    edits, words = events[idx]
                    w, V = len(edits), bytes.fromhex(words)
                    if pair and not called:
                        self.assertGreater(w, 0)
                        self.assertEqual(A, 4)
                        # Pay one and buy two units of nonrefundable credit.
                        called = True
                        A += 1
                    ask = bool(pair) and A >= 5
                    saving, seen = serve(V, pair if ask and w < 2 else None)
                    A += saving - int(ask) - (2 * min(w, 2) if pair else 0)
                    pair = buy(V, seen, "ack") if A >= 5 else None
                    A -= int(bool(pair))
                    self.assertGreaterEqual(A, 0)
                    if name == [[120, 1]] and called:
                        self.assertLessEqual(w, 1)
                        self.assertGreaterEqual(A, 5)
                    successful += int(bool(saving)) * counts[i]
                self.assertTrue(called)
                total += (7 - A) * counts[i]
            base = next(d for a, b, d in prior if a == 6 and not b)
            self.assertEqual(total, base["excess"] + 144)
            self.assertEqual(successful, base["success"])

    def test_owners(self):
        for sites, scores in self.report["crossing"]:
            self.assertEqual(min(scores), 113)
            self.assertEqual(sites[0][1], [31, 32])
            self.assertEqual(sites[2][1], [79])
            self.assertEqual(sites[3][1], [80])
        q = self.report["protected"]
        self.assertEqual(q["optimal"][2], [84, 6])
        self.assertTrue(
            all(x[0][0] <= min(x[3][0], x[4][0]) <= x[2][0] for x in q["profiles"])
        )

    def test_packed(self):
        from composition.fiftyfour._borrow import Routes
        from composition.fiftysix.firstvacancy import supplies
        from composition.fiftysix.latepacking import INDEPENDENT
        from composition.fiftythree.owners import sources

        P, plans = sources()
        I = set(INDEPENDENT)
        self.assertTrue({87, 112, 132, 140} <= I)
        self.assertFalse(I & {32, 157, 170, 214})
        for j, plan in enumerate(plans):
            masks, neighbors, replacements = supplies(Routes(P, plan))
            names = {i: sorted(m) for i, m in enumerate(masks) if m & {132, 140}}
            self.assertTrue({132, 140} <= set().union(*map(set, names.values())))
            self.assertEqual(names, {39: [27, 132, 191], 50: [42, 140]})
            self.assertEqual(neighbors[208], {22, 62, 114})
            self.assertEqual([i for i, M in enumerate(masks) if 208 in M], [19])
            self.assertCountEqual(
                [M for M in replacements if 208 in M],
                [{208}, {208, 22}, {62, 114, 208}],
            )
            for path, earlier, _, _, C in read("firstvacancy")[j]["rows"]:
                j0 = path.index(208)
                self.assertEqual(path[j0 - 2 : j0], [69, 114])
                self.assertFalse(set(C[-1]) & {62, 114, 208, 22})
                if path[-1] == 170:
                    self.assertFalse(set(names) & set(earlier + [59, 78]))

    def test_fibres(self):
        r = self.report["fold"]
        self.assertEqual(len(r["disjoint"]), 120)
        self.assertEqual(len(r["homes"]), 28)
        self.assertEqual(r["core"], 221)
        self.assertTrue(
            all(t == y - x and t.bit_count() == 1 for x, y, t in r["proper_up"])
        )


if __name__ == "__main__":
    unittest.main()
