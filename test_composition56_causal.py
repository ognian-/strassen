"""Exact bought comparisons on date windows and deliberate costly continuations."""

import unittest
from collections import Counter
from itertools import product

from composition.fiftyfour.latepilot import levels
from composition.fiftysix import causalcode, causalprice
from composition.fortyseven.common import past


class CausalReceipt(unittest.TestCase):
    def test_receipt_reconstruction(self):
        # Decoder only sees the received word and replies. Recompute all
        # plausible dates from the history, independent of the two-pool update.
        for e, f, table in past(56, "causalcode")["windows"]:
            for n, row in enumerate(table):
                for repeat, record in enumerate(row):
                    if record is None:
                        continue
                    q, words = record
                    for y in range(1 << n):
                        stack = [()]
                        while stack:
                            history = stack.pop()
                            valid = [
                                d
                                for d, w in enumerate(words)
                                if (w ^ y).bit_count()
                                + sum((d <= j) != a for j, a in history)
                                <= 1
                            ]
                            if len(valid) <= 1:
                                continue
                            ask = min(valid)
                            self.assertLess(len(history), q)
                            self.assertTrue(e <= ask < 13 - f)
                            if history:
                                self.assertGreaterEqual(
                                    ask, history[-1][0] + int(not repeat)
                                )
                            stack.extend([(*history, (ask, a)) for a in range(2)])

    def test_harmonic_necessity(self):
        # Exhaust the small allocations and actual occupied-neighbour counts.
        for n in range(4):
            for m in (3, 5):
                lower = causalprice.limit(n, m)[1]
                for words in product(range(1 << n), repeat=m):
                    degrees = Counter(words)
                    charge = max(
                        2 * degrees[w]
                        + sum(degrees[w ^ (1 << k)] for k in range(n))
                        - 1
                        for w in range(1 << n)
                    )
                    self.assertGreaterEqual(charge, lower)
        a = past(56, "causalprice")["charges"]
        self.assertEqual([t[2] for t in a], [25, 19, 13, 8, 5, 3, 1])
        self.assertEqual([t[0] for t in a if t[1] != t[2]], [2, 4, 5])

    def test_earliest_cut(self):
        for size in range(2, 8):
            for x in product((False, True), repeat=size):
                C = tuple(i for i, t in enumerate(x) if t)
                S = tuple(i for i, t in enumerate(x) if not t)
                self.assertEqual(causalcode.solve(C, S, True), len(C) + size - 1)
        w = past(56, "causalbill")
        self.assertEqual(min(map(min, w["margins"])), 2305)

    def test_error_free_codes(self):
        z = past(56, "causalcode")
        self.assertEqual([t[2] for t in z["prior"]], [8, 10, 6, 10])
        self.assertEqual(z["letters"][1], ["current_free", [56112, 3, 9], [0, 6, 11]])
        # Minimum number of exact letters if the advice and reply are sound.
        for e, f, t in z["windows"]:
            count = min(13 - e - f, (13 - e) // 2)
            self.assertGreaterEqual(13 - count, 7)
            self.assertEqual(13 - count == 7, e <= 1 and e + f <= 7)
            self.assertEqual(
                t[6][0] is not None, e + f <= 7 and e <= 3 or e + f == 8 and e <= 1
            )
            self.assertEqual(t[6][1] is not None, e + f <= 8)

    def test_stop(self):
        z = past(56, "causalwork")
        self.assertEqual(z["old"][1:5], [11, 60, 1, 0])
        events = [t[0] for h, a in z["strides"] for t in a["decisions"] if t[3]]
        self.assertEqual(events, [111163])
        d = z["controlled"]
        options = [(1152 - 47 * i - 25 * j) for i in range(65) for j in range(65 - i)]
        self.assertEqual(max(t for t in options if t < 601), 598)
        self.assertIn(601, options)
        success = 0
        for i, _, found in d["answers"]:
            u, v = d["pilots"][i][2:]
            for name, j, dt, late, margin, delta, *_ in found:
                if margin != 601 or name not in ("late", "box"):
                    continue
                a, b = d["services"][j][2:]
                row = {
                    "training": d["training"],
                    "batches": [*d["prefix"], [u, v, a, b, False], *d["follow"][name]],
                }
                values = levels(row)
                self.assertEqual(delta, values[dt - 6][0] - values[late - 6][0])
                self.assertEqual(delta > 0, name == "late")
                success += 1
        self.assertEqual(success, 4)
