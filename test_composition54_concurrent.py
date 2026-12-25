from itertools import product
from math import comb
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.permits import cap, fits, profiles
from composition.liv_pilot.edits import base, read


class Parallel(TestCase):
    def test_batch(self):
        # Direct 25-axis one-round projection to just the three
        # coordinates on which c can have an effect in this round.
        for k in range(1, 4):
            traces = [[] for _ in range(32)]
            for a, x, u in product((-1, 0, 1), repeat=3):
                if sum(t != 0 for t in (a, x, u)) > k:
                    continue
                for j in range(32):
                    g = base(j) | {"c": j + a, "x": 1 + x, "u": u}
                    traces[j].append(None if min(g.values()) < 0 else read(g)[10] == 0)
            self.assertEqual(len(set(map(tuple, traces))), k + 1)
        w = past(54, "concurrent")
        self.assertEqual(
            [x[3:5] for x in w["prices"][:6]],
            [[9, 7], [5, 4], [4, 3], [4, 2], [3, 2], [3, 2]],
        )
        self.assertEqual(w["literal"][0][-1], [16, 1040])

    def test_hall(self):
        # Capacity by explicit occupation of dates on four axes.
        for row in product((1, 2, 3), repeat=3):
            sets = [(0, 0, 0, 0)]
            for k in row:
                sets = {
                    tuple(x + y for x, y in zip(v, f, strict=True))
                    for v in sets
                    for f in product(range(2), repeat=4)
                    if sum(f) <= k
                }
            for p in product(range(4), repeat=4):
                z = sorted([*p, 0, 0, 0], reverse=True)
                self.assertEqual(
                    fits(tuple(sum(z[:i]) for i in range(1, 8)), cap(row)), p in sets
                )
        self.assertEqual(max(map(sum, profiles())), 15)

    def test_prices(self):
        w = past(54, "permits")
        self.assertEqual(
            [t[:3] for t in w["front"]],
            [[0, 3, 57], [0, 4, 46], [1, 2, 36], [1, 3, 33]],
        )
        self.assertEqual(len(w["cases"]), 2 * len(list(profiles())))
        for key, h, b, v, _, proof in w["front"]:
            self.assertEqual(
                b,
                sum(
                    (sum(comb(25, i) * 2**i for i in range(k + 1)) - 1).bit_length()
                    for k in v
                ),
            )
            records = []
            for j in range(32):
                trace = []
                for _, W in proof:
                    g = base(j)
                    for i, (k, B) in enumerate(zip(v, W, strict=True)):
                        self.assertLessEqual(len(B), k)
                        self.assertEqual(len({t[0] for t in B}), len(B))
                        for s, d in B:
                            g[s] += 1 if d == "+" else -1
                        if min(g.values()) < 0:
                            trace.append((i, None))
                            break
                    else:
                        q = read(g)
                        trace.append(
                            (h, tuple((t > 0) - (t < 0) if key else bool(t) for t in q))
                        )
                records.append(tuple(trace))
            self.assertEqual(len(set(records)), 32)
