import unittest
from fractions import Fraction as Q
from itertools import permutations
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from composition.fiftyseven import jointorders as j
from composition.fortyseven.common import past


class JointPricing(unittest.TestCase):
    def test_orders(self):
        # A small physical alphabet with a disjunctive requirement and
        # different per-history reduced lengths.
        U = [3, 8, 11, 16, 19]
        rows = [
            ([(3, 8, -3), (8, 3, -8)], (1 << 2, 1 << 7), [1 << 2 | 1 << 7]),
            (
                [(11, 16, 11, -16), (16, 11, -16, 11)],
                (1 << 10, 1 << 15),
                [1 << 10 | 1 << 15],
            ),
            ([(3, 19, -3), (19, 19)], (1 << 2 | 1 << 18,), [1 << 2, 1 << 18]),
            (
                [(11, 8, 19), (16, 8, 11)],
                (1 << 10 | 1 << 15, 1 << 7),
                [1 << 7 | 1 << 10, 1 << 7 | 1 << 15],
            ),
        ]
        with TemporaryDirectory() as h:
            f = Path(h) / "program"
            run(
                [
                    "g++",
                    "-std=c++20",
                    "-O1",
                    str(Path(j.__file__).with_name("_jointorders.cpp")),
                    "-o",
                    str(f),
                ],
                check=True,
            )
            for free in (False, True):
                G = [
                    (r, q, min((*j.bill(r, x, free), x) for x in sets))
                    for r, q, sets in rows
                ]
                all_orders = list(permutations(U))
                totals = [j.evaluate(w, G, free) for w in all_orders]
                costs = [
                    (max(h for z, e, h, g, b in T), sum(e for z, e, h, g, b in T))
                    for T in totals
                ]
                peaks = [-1, *sorted({k for k, t in costs})]
                raw = check_output(
                    [str(f)], input=j.feed([U], [G], free, peaks), text=True
                )
                lines = iter(raw.splitlines())
                for cap in peaks:
                    subset = all_orders
                    if cap >= 0:
                        optimum = min(v for k, v in costs if k <= cap)
                        self.assertEqual(int(next(lines)), optimum)
                        subset = [
                            w
                            for w, (k, v) in zip(all_orders, costs, strict=True)
                            if k <= cap and v == optimum
                        ]
                    opt = []
                    for _ in range(int(next(lines))):
                        a, b, *order = map(int, next(lines).split())
                        w = tuple(U[i] for i in order)
                        self.assertIn(w, subset)
                        opt.append((a, b, w))
                    H = j.hull(opt)
                    control, _ = j.direct(U, G, free, subset)
                    self.assertEqual([x[:3] for x in H], [x[:3] for x in control])
                self.assertIsNone(next(lines, None))

    def test_archive(self):
        original = past(57, "jointorders")
        ties = past(57, "allpareto")
        for mode, peak in [("based", (379, 52)), ("free", (563, 58))]:
            curves = []
            for F in (
                original[mode]["joint"],
                ties[mode]["all"],
                original[mode]["earlier"],
            ):
                H = [(Q(u), c, z, w) for u, c, z, w in F]
                self.assertEqual(H, j.hull([(a, b, p) for t, a, b, p in H]))
                curves.append(H)
            points = {x for H in curves for x, *_ in H}
            savings = []
            for t in points:
                a, b, c = [j.value(H, t) for H in curves]
                self.assertLessEqual(a, b)
                self.assertLessEqual(b, c)
                savings.append((b - a, t))
            self.assertEqual(max(savings), peak)
            for k, source in enumerate(
                [
                    original[mode]["interval"],
                    ties[mode]["interval"],
                    original[mode]["previous"],
                ]
            ):
                a, b = map(Q, source)
                late, z = original[mode]["late"]
                self.assertEqual(j.value(curves[k], a), late + z * a)
                self.assertEqual(j.value(curves[k], b), original[mode]["fixed"])
                mid = (a + b) / 2
                self.assertLess(
                    j.value(curves[k], mid),
                    min(late + z * mid, original[mode]["fixed"]),
                )


if __name__ == "__main__":
    unittest.main()
