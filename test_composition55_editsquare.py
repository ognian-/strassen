"""Independent full permutation replay at the disconnected compiler targets."""

import unittest
from collections import Counter
from itertools import permutations

from composition.fiftyfive.editsquare import dataset
from composition.fiftythree._cut import check
from composition.fortyseven.common import past


def components(active):
    pending = set(active)
    C = []
    while pending:
        frontier = [pending.pop()]
        for x in frontier:
            for i in range(len(x) - 1):
                y = x[:i] + (x[i + 1], x[i]) + x[i + 2 :]
                if y in pending:
                    frontier.append(y)
                    pending.remove(y)
        C.append(min(frontier))
    return sorted(map(list, C))


class Squares(unittest.TestCase):
    def test_counts(self):
        d = past(55, "editsquare")
        self.assertEqual(d["totals"], [2141, 5907, 6699, 139172, 57155, 160, 131])
        self.assertEqual(
            Counter(
                None if v["direct"] is None else v["direct"] - v["distance"]
                for v in d["cases"]
            ),
            {0: 55, 1: 6, None: 8},
        )

    def test_splits(self):
        d = past(55, "editsquare")
        for data, v in zip(dataset(), d["cases"], strict=True):
            i, j, T, p, k, h, ex, _, start, end = data
            self.assertEqual(v["id"], [i, j, ex])
            if not v["splits"]:
                continue
            self.assertEqual(i, 1)
            self.assertIn(j, [3, 5])
            # Replay one maximally disconnected set from each of the two targets.
            z = max(v["splits"], key=lambda x: len(x["representatives"]))
            active = {1: [], 2: []}
            for order in permutations(range(len(z["moves"]))):
                x = [row[:] for row in start]
                maxfee = 0
                for move in order:
                    l, a, b, u, w = z["moves"][move]
                    if any(
                        row >> u & 1 == 0 or row >> w & 1 for row in x[l][a : b + 1]
                    ):
                        break
                    for t in range(a, b + 1):
                        x[l][t] ^= 1 << u | 1 << w
                    maxfee = max(
                        maxfee,
                        sum(check(T, r, p, y) for r, y in enumerate(x))
                        - sum(k["bills"]),
                    )
                    if maxfee > 2:
                        break
                else:
                    self.assertEqual(x, end)
                    for h, seq in active.items():
                        if maxfee <= h:
                            seq.append(order)
            self.assertEqual(
                [len(x) for x in active.values()], [r[1] for r in z["prices"]]
            )
            self.assertEqual(components(active[1]), z["representatives"])
            self.assertEqual(len(components(active[2])), 1)
