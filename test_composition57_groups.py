from itertools import permutations
from unittest import TestCase

from composition.fiftyseven import groups as g
from composition.fiftysix.thirdloan import classes
from composition.fortyseven.common import past


class Six(TestCase):
    def test_bill(self):
        item = past(57, "groups")
        self.assertEqual(len(item["original"]), 67)
        self.assertEqual(sum(item["original"]), 203)
        S, x, y0, y, moves = g.sample()
        self.assertEqual([x, y0], item["start"])
        self.assertEqual(y, item["end"])
        h = item["schedules"][0]
        self.assertEqual(h["costs"], [49, 38])
        self.assertEqual(h["allowed"], [112536, 1, 39900])
        values = {1 << i: c for i, c in enumerate(h["prices"]) if c}
        for m in range(64):
            v = y0.copy()
            for idx, (_, i, j, r, q) in enumerate(moves):
                if m >> idx & 1:
                    for date in range(i, j + 1):
                        self.assertEqual(v[date] & (r | q), r)
                        v[date] ^= r | q
            excess = g.old.check(S, 1, values, v) - 38
            self.assertEqual(excess, h["marks"][m])
            self.assertEqual(
                excess,
                sum(
                    [f, f + 1, f + 1, 0][(m >> (2 * j)) & 3]
                    for j, f in enumerate((5, 5, 3))
                ),
            )
        self.assertEqual(v, y)

    def test_words(self):
        h = past(57, "groups")["schedules"][0]
        answers = [row["solutions"] for row in h["outcomes"]]
        self.assertEqual([sum(a[1] for a in v) for v in answers], [18, 428, 1086, 1840])
        self.assertEqual(
            [v[2:] for v in answers[1]], [[[48] * 3, 15], [[48] * 3, 15], [[140], 15]]
        )
        W = set(g.calendar(h["marks"], 14))
        expected = {
            "".join(v)
            for v in permutations("012345")
            if int(v[0]) // 2 == int(v[1]) // 2
        }
        self.assertEqual(W, expected)
        groups = classes(W)
        self.assertEqual(sorted(len(v) for v in groups), [48, 48, 48])
        self.assertEqual(
            len(
                {
                    tuple(sorted(x[i : i + 2]))
                    for x in W
                    for i in range(5)
                    if x[:i] + x[i : i + 2][::-1] + x[i + 2 :] in W
                }
            ),
            15,
        )

    def test_free_destination(self):
        z = past(57, "uniqueprice")
        self.assertEqual(z["allowed"], [6672, 1, 1064])
        self.assertEqual(z["costs"], [83, 63])
        for h, row, count in zip(
            range(20, 27), z["outcomes"], (0, 0, 144, 144, 432, 432, 720), strict=True
        ):
            self.assertEqual(row["budget"], h)
            self.assertEqual(len(row["solutions"]), int(count > 0))
            self.assertEqual(len(g.calendar(z["marks"], h)), count)
            if count:
                ((instructions, n, groups, pairs),) = row["solutions"]
                self.assertEqual([x[-1] for x in instructions], [5, 5, 23, 23, 61, 61])
                self.assertEqual([n, pairs], [count, 15])
                self.assertEqual(groups, [48, 48, 48] if count == 144 else [count])
