"""Independent short certificates for the one-sided reader."""

from itertools import product
from unittest import TestCase

from composition.sixtyone.calibrations import old
from composition.sixtyone.calibrationsreader import directed, read, trial


class Sharp(TestCase):
    def test_batch(self):
        D = old(61, "calibrationsreader")
        leaves = {x: row for x, *row in D["codes"]}
        for w in map("".join, product("01", repeat=3)):
            (x,) = (t for t in leaves if w.startswith(t))
            self.assertEqual(
                leaves[x],
                [int(w.startswith(p)) for p in ("1", "01", "001", "11")]
                + [9 - 4 * len(x)],
            )
            self.assertGreaterEqual(1 + 2 * len(x) - 4 - len(x), -1)
        self.assertEqual(
            sum(v for _, _, d in D["all"] for _, i, v in d if i == 1), 4068
        )

    def test_late(self):
        D = old(61, "calibrationsreader")
        self.assertEqual(directed(512, 170), D["late"][0])
        n, p, _, j, (q, r, spent, modes, (check,)) = D["late"][-2]
        t, d, s, g, f = check
        self.assertEqual((n, p, j, q, r, f), (8192, 6144, 12248, 16380, 3371, 12379))
        self.assertTrue(spent)
        self.assertEqual(f, 2 * t - s)
        k = 2 * d - s + g
        u = n - t + d
        self.assertEqual(k, 161)
        self.assertEqual(modes["truth"], k + 2 * ((u - 2 * k) // 5) + (u - 2 * k) % 5)
        self.assertLessEqual(q, 2 * n)

    def test_skew_faults(self):
        # Force the selective service to see every legal three-letter prefix.
        def skew(x):
            trace = []
            w = ""

            def ask(P, mode, *args):
                nonlocal w
                t = len(P[0]) - 1
                if mode == "bootstrap":
                    w += "11" if len(P) == 3 else "1"
                elif mode == "full":
                    w += "00" if len(P) == 3 else "000"
                elif mode == "cross" and len(w) < 182:
                    self.assertEqual(t, len(w))
                    w = (w + x).ljust(182, "0")
                trace.append((mode, len(P)))
                return tuple(int(w.startswith(v)) for v in P)

            # Once skew has occurred the word has already been completed.
            def visit(P, mode, *args):
                if len(w) < 182:
                    return ask(P, mode, *args)
                return tuple(int(w.startswith(v)) for v in P)

            self.assertEqual(read(182, visit)[0], w)
            self.assertEqual(trace[-1], ("cross", 4))
            start = sum(v for _, v in trace[:-1])
            for i, j in product(range(start, start + 4), (0, 1)):
                self.assertLessEqual(trial(w, i, j)[0], 367)

        for x in map("".join, product("01", repeat=3)):
            skew(x)
