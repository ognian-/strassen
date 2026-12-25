from collections import Counter
from itertools import permutations, product
from unittest import TestCase

from composition.fiftyfour import fillings, readflags, visits
from composition.fiftyfour.common import old, past
from composition.fiftythree.reroute import distance


class RivalTests(TestCase):
    def test_strict(self):
        z = past(54, "fillings")
        self.assertEqual(z["controls"][1]["prices"], [-2, -1, -2, -1])
        for p in [z["all_cross"], *(z for q in z["trees"] for z in q["witnesses"])]:
            d = p["d"]
            e = p["e"]
            x, y = p["lists"]
            n = len(x)

            def legal(p, d=d, x=x, y=y):
                return Counter(
                    next((j for j in range(d) if (x[i] - y[v]) % 3 ** (j + 1)), d)
                    for i, v in enumerate(p)
                )

            for j, (count, path) in enumerate(
                zip(p["prices"], p["paths"], strict=True)
            ):
                if count < 0:
                    self.assertFalse(path)
                    continue
                self.assertEqual(len(path), count + 1)
                self.assertEqual(legal(path[0][:e]), dict.fromkeys(range(d), e // d))
                for i, q in enumerate(path):
                    self.assertEqual(sorted(q), list(range(n)))
                    if i:
                        self.assertEqual(len(distance(path[i - 1], q)), 1)
                    if i or not j % 2:
                        self.assertNotIn(d, legal(q))
                        if j >= 2:
                            self.assertGreaterEqual(
                                min(legal(q)[r] for r in range(d)), e // d
                            )
                self.assertEqual(legal(path[-1]), dict.fromkeys(range(d), n // d))
        self.assertEqual(z["all_cross"]["prices"][:2], [4, 4])
        self.assertEqual(
            [q["trees"] for q in z["trees"]], [8786, 616709, 616709, 48542122]
        )
        self.assertEqual(max(t[2] for t in z["trees"][-1]["all"]), 6)

    def test_lower(self):
        # Actual trit values without the tree quotient, first two lists fixed
        # up to labels, all 9^4 assignments for the late positions.
        counts = Counter()
        for u, v, w, q in product(range(9), repeat=4):
            a = [7, 8, u, v]
            b = [6, 5, w, q]
            try:
                z = fillings.profile(2, 2, a, b)
            except AssertionError:
                # The only excluded records have no balanced final target.
                self.assertFalse(
                    any(
                        all((a[i] - b[t]) % 9 for i, t in enumerate(p))
                        and sum(bool((a[i] - b[t]) % 3) for i, t in enumerate(p)) == 2
                        for p in permutations(range(4))
                    )
                )
                continue
            counts[tuple(z["prices"])] += 1
        self.assertIn((3, 2, 3, 2), counts)
        self.assertLessEqual(max(j[0] for j in counts), 3)

    def test_flow(self):
        r = past(54, "visits")
        a = next(x for x in r if (x["sign"], x["t"]) == (1, 12))
        self.assertEqual(
            [sum(h[-1] for h in y["costs"]) for y in a["results"]], [7, 7, 0, 4]
        )
        for x in r:
            for y in x["results"]:
                for _, lower, actual in y["costs"]:
                    self.assertEqual(lower, actual)
        # One release has to move through a second occupied endpoint.
        ages = [(0, 0), (0, 1), (3, 0)]
        a = {0: 1, 1: 0, 2: 8}
        result, _, _ = visits.improve(a, ages, [1, 1, 1, 0], [2, 3])
        self.assertEqual(result, {0: 2, 1: 0, 2: 1})

    def test_flags(self):
        z = old("addresses")
        x = past(54, "readflags")
        for record, cnt in zip(x, (111, 327), strict=True):
            self.assertTrue(all(r["trit_risk"] for r in record["data"]))
            self.assertEqual(
                next(r for r in record["data"] if len(r["cuts"]) == 3)["trit_risk"], cnt
            )
        # Verify directly on unpooled records, retaining the non-corrupted copy
        # of an edge when two event records give the same reading.
        data = readflags.get("rival")["data"]
        events = [
            readflags.events(s, 81, 243, k[1])
            for s, k in zip((-1, 1), data, strict=True)
        ]
        r = next(t for t in x[0]["data"] if len(t["cuts"]) == 3)
        cuts = [z["cuts"][i] for i in r["cuts"]]
        H = []
        for ev in events:
            H.append(
                [
                    (a % 3 + 3 * (a // 3 % 3 == 1), b % 9 + 9 * (b // 9 % 3 == 2), u, v)
                    for (a, b, u, v), _ in ev
                ]
            )
        for i, E in enumerate(H):
            for side in range(2):
                bad = 0
                for j, row in enumerate(E):
                    candidate = list(row)
                    step = (3, 9)[side]
                    candidate[side] = (candidate[side] + step) % (2 * step)
                    E[j] = tuple(candidate)
                    bad += not all(readflags.verify([set(h) for h in H], cuts))
                    E[j] = row
                self.assertEqual(bad, r["hits"][i][side])
