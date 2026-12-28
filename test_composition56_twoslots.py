"""Simulate the two scratch registers on every pair of physical binary inputs."""

from unittest import TestCase

import numpy as np

from composition.fiftyfour.common import old, past


class TestTwoSlots(TestCase):
    def test_schedule(self):
        data = past(56, "twoslots")
        word = past(55, "sixpairs")["words"][42][3]
        self.check_order(data, word, 45)

    def check_order(self, data, word, expected):
        X, Y = np.ogrid[:512, :512]
        store = {}
        for op, values in zip("xy", (X, Y), strict=True):
            for i in range(9):
                store[(op, 1 << i)] = ((values >> i) & 1).astype("uint8")
        regs = [None, None]
        out = np.zeros((512, 512), dtype="uint8")
        writes = adds = 0
        products = []

        def read(side, code):
            arg = side, code
            if arg in store:
                return store[arg]
            return next(t[1] for t in regs if t and t[0] == arg)

        for op, slot, u, v in data["witness"][-1]:
            if op in ("x", "y"):
                regs[slot] = ((op, u ^ v), read(op, u) ^ read(op, v))
                adds += 1
                continue
            if op == "p":
                products.append(u)
                a, b, _ = word[u]
                r = read("x", a) & read("y", b)
            else:
                self.assertEqual([x[0] for x in regs], ["output"] * 2)
                r = regs[0][1] ^ regs[1][1]
                adds += 1
            regs[slot] = ("output", r)
            out ^= r * v
            writes += v.bit_count()
        self.assertEqual(sorted(products), list(range(15)))
        self.assertEqual(adds + writes - 8, expected)
        truth = np.zeros_like(out)
        for i, col in enumerate(old("lift")["target"]):
            for j in range(9):
                val = (col >> (9 * j)) & 511
                if val:
                    truth ^= store["x", 1 << i] * store["y", 1 << j] * val
        np.testing.assert_array_equal(out, truth)

    def test_separation(self):
        T = past(56, "twoslots")
        S = past(55, "sixpairs")
        self.assertEqual(len(T["first"]), 184)
        for i, lo, s, h in T["first"]:
            _, _, f, w, _ = S["words"][i]
            self.assertEqual(s, lo + len(S["scripts"][f[-1]][2]) + 7)
            self.assertIn(
                sum(min(x.bit_count(), y.bit_count()) > 1 for x, y, z in w),
                range(7, 11),
            )
        self.assertEqual([i for i, *_, a in T["first"] if a < 45], [59])
        self.assertEqual(T["refined"], [[59, 27, 43, 45]])
        self.assertEqual(T["first"][42], [42, 27, 43, 45])
        self.assertEqual(T["old"], [[3, 32], [4, 54], [5, 31], [6, 12], [7, 3]])
