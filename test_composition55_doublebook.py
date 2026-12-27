import ctypes
from itertools import product
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.fiftyfive import doublebook as app
from composition.fiftyfour.common import past


class DoubleBook(TestCase):
    def test_direct(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "app.so"
            check_call(
                [
                    "g++",
                    "-std=c++20",
                    "-O2",
                    "-fPIC",
                    "-shared",
                    Path(app.__file__).with_name("_doublebook.cpp"),
                    "-o",
                    path,
                ]
            )
            lib = ctypes.CDLL(str(path))
            lib.scores.restype = None
            for active in (
                [2],
                [6, 7, 8],
                [258, 259, 261, 262],
                [3, 4, 6, 8, 10, 11, 12, 14],
            ):
                g = app.Group.make(list(active))
                C = app.curves(lib, g)
                loc = list(range(g.start, active[-1] + 2))
                direct = {}
                for bits in product([0, 1], repeat=len(active)):
                    short = {a for a, b in zip(active, bits, strict=True) if b}
                    hit = {s + d for s in short for d in (-1, 0, 1)}
                    long = set(active) - hit
                    cap = 4 * len(short) + 2 * len(long)
                    rewards = [
                        3 if s in short else 2 if s in long else int(s in hit)
                        for s in loc
                    ] + [0]
                    direct.setdefault(cap - g.load, []).append(
                        (6 * sum(rewards) - 5 * cap - g.score, rewards)
                    )
                for i, row in enumerate(C):
                    for j, v in enumerate(row):
                        self.assertEqual(
                            v,
                            {
                                k: max(s + 6 * (g[i] + g[j]) for s, g in cases)
                                for k, cases in direct.items()
                                if max(s for s, g in cases) >= -36
                            },
                        )

    def test_triple(self):
        g = app.Group.make([258, 259, 261, 262])
        events = [
            {
                z
                for z in g.plans
                if x in g.coordinates(z)
                or (x not in g.sites and x in g.coordinates(app.union(z)))
            }
            for x in (257, 260, 262)
        ]
        self.assertTrue(all(x & y for x in events for y in events))
        self.assertFalse(set.intersection(*events))
        m = past(55, "doublebook")
        self.assertEqual(sum(m["statuses"].values()), 2**32)
        self.assertEqual(m["statuses"]["first_lost"], 99 * 65536)
        self.assertEqual(
            [x[2:] for x in m["conditional_file"][1]],
            [[1098859, 137358, "fc0060"], [1098874, 137360, "fc007bf9c0"]],
        )
