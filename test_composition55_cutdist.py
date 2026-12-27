"""Cross-check the shortest paid routes with the full product graph on three dates."""

import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from composition.fiftyfive import cutdist
from composition.fiftythree._cut import check, preprocess, source, table
from composition.fortyseven.common import past


def adjacent(a, b):
    changes = [(k, x & ~y, y & ~x) for k, (x, y) in enumerate(zip(a, b)) if x != y]
    return (
        changes
        and changes[-1][0] - changes[0][0] + 1 == len(changes)
        and all(x.bit_count() == 1 for x in changes[0][1:])
        and len({t[1:] for t in changes}) == 1
    )


class Distances(unittest.TestCase):
    def test_graph(self):
        slots = [(2, {1, 16, 8}), (2, {1, 16, 8}), (2, {4, 1, 16}), (0, set())]
        fees = {1: 3, 4: 2, 8: 1, 16: 3}
        T = [table(slots, l) for l in range(2)]
        bills = [
            {x: check(slots, l, fees, x) for x in product(*t)} for l, t in enumerate(T)
        ]
        base = [min(r.values()) for r in bills]
        levels = {}
        for x, y in product(*bills):
            levels[x, y] = bills[0][x] + bills[1][y] - sum(base)
        starts = [z for z in levels if not levels[z]]
        raw = []
        for h in (0, 1):
            order = [(x, y) for x, y in starts if all(a & b == b for a, b in zip(x, y))]
            d = {z: 0 for z in order}
            for x, y in order:
                for (u, v), cost in levels.items():
                    if (
                        cost <= h
                        and (u, v) not in d
                        and ((x == u and adjacent(y, v)) or (y == v and adjacent(x, u)))
                    ):
                        d[u, v] = d[x, y] + 1
                        order.append((u, v))
            raw.append([d.get(z, 100) for z in starts])
        seen = Counter(zip(*raw))
        self.assertEqual(seen, {(0, 0): 6, (1, 1): 2, (100, 2): 1})
        with TemporaryDirectory() as t:
            exe = str(Path(t) / "check")
            check_call(
                [
                    "g++",
                    "-std=c++20",
                    str(Path(cutdist.__file__).with_name("_cutdist.cpp")),
                    "-o",
                    exe,
                ]
            )
            row = cutdist.one(
                exe,
                slots,
                [preprocess(z) for z in T],
                fees,
                False,
                {"bills": base},
                [8, 9],
            )
        self.assertEqual(sum(row["sizes"][:2]), 6)
        self.assertEqual(
            Counter((u, v) for _, u, v, n in row["joint"] for _ in range(n)), seen
        )

    def test_farthest(self):
        results = past(55, "cutdist")
        self.assertEqual(
            sum(sum(n for _, n in r["sharp"]) for r in results.values()), 77590200
        )
        for i, k, S, P in source():
            for j, p in enumerate(P[1:]):
                r = results.get(f"{i}/{k}/{j}")
                if not r:
                    continue
                q = r["farthest"]
                schedules = [x[:] for x in q["start"]]
                base = sum(check(S, l, p, X) for l, X in enumerate(schedules))
                counts = 0
                for l in sorted(range(2), key=q["final"].__getitem__):
                    X = schedules[l]
                    for a, b, x, y, _ in q["moves"][l]:
                        counts += 1
                        for z in range(a, b + 1):
                            self.assertEqual((X[z] >> x & 1, X[z] >> y & 1), (1, 0))
                            X[z] ^= (1 << x) | (1 << y)
                        self.assertLessEqual(
                            sum(check(S, l, p, U) for l, U in enumerate(schedules))
                            - base,
                            1,
                        )
                self.assertEqual(counts, r["positive"][-1][0])
                self.assertEqual(schedules, q["end"])
                self.assertTrue(all(x & y == y for x, y in zip(*schedules)))
