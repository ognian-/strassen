"""Fresh hidden-write certs. Exact physical obstructions and exhaustive tracker failures."""

import unittest
from itertools import product

from composition.fiftyfive._guard import BLOCKS, local, resolve, winners
from composition.fiftyfive.guardproof import past as original
from composition.fiftyfive.guardproof import profile, schedules, swaps
from composition.fiftysix.swapsafe import METHODS, play
from composition.fiftysix.swaptwo import state, twice
from composition.fortyseven.common import past


class MissedWrite(unittest.TestCase):
    def test_receipt(self):
        for m in range(10):
            for mode in METHODS:
                expected = set()
                for bad in range(-1, m):
                    for lost in (0, 1):
                        C = B = pay = 0
                        for j in range(m):
                            if C + B >= (1 if mode == "zero" else 2):
                                break
                            fail = mode != "ideal" and j == bad and lost == 0
                            C += int(not fail)
                            pay += 1
                            if mode == "ack":
                                pay += 1
                                if not (j == bad and lost == 1):
                                    B |= int(fail)
                        expected.add((pay, C + B < (1 if mode == "zero" else 2)))
                cases = {state(m, mode, False)}
                if m:
                    cases.add(state(m, mode, True))
                self.assertEqual(expected, cases)
                if mode == "ack":
                    self.assertEqual({v for _, v in cases}, {m < 2})

    def test_no_blind_duplicate(self):
        # Even with arbitrary first and second proposed target states, a
        # saturating bit in parallel cannot survive one dropped write.
        for first in product(range(3), range(2)):
            permitted = {(0, 0), first, (first[0], 0), (0, first[1])}
            if (0, 0) in (first, (first[0], 0), (0, first[1])):
                # Missing the first leaves the initial state, so the
                # second ordinary write looks like a lone successful one.
                continue
            for second in product(range(first[0], 3), range(first[1], 2)):
                failed = {(first[0], second[1]), (second[0], first[1])}
                self.assertTrue(permitted & failed)

    def test_physical(self):
        cases = past(56, "swapfault")
        _, cut, p = next(iter(schedules()))
        for name, rows in cases.items():
            h = original(32, "peak")[0][-1][:]
            for move in rows[-1]:
                h = dict(swaps(p, cut, h))[move]
            V = profile(p, h)
            self.assertEqual(V.hex(), rows[2])
            if name == "failed":
                P = local(V, BLOCKS)
                for i in rows[4:6]:
                    h = dict(swaps(p, cut, h))[i]
                W = profile(p, h)
                self.assertEqual(W.hex(), rows[6])
                self.assertNotEqual(resolve((2, P), W)[0], winners(W))
            else:
                self.assertTrue(twice(V, BLOCKS))

    def test_every_prefix(self):
        z = past(56, "swapsafe")
        for edition in z["series"]:
            for _, _, rows in edition:
                for A, _, mode, peak, last, high, fields, hist in rows:
                    self.assertLessEqual(peak, A)
                    self.assertLessEqual(high, peak * 144)
                    if hist:
                        self.assertEqual(len(hist), 121)
                        self.assertEqual(max(hist), high)
                    bill = sum(fields[:3]) - fields[3]
                    self.assertGreaterEqual(last, bill)
                    if mode in ("ideal", "ack"):
                        self.assertEqual(bill, last)

    def test_drop_even_at_inverse(self):
        for q in past(56, "swapstreams"):
            events = q[2]
            V = bytes.fromhex(events[q[3][0][0]][1])
            for mode in ("ideal", "ack", "zero", "two"):
                prefix, _ = play([(0, V), (2, V)], mode, 48, False)
                self.assertEqual(
                    prefix[-1], {"ideal": 5, "ack": 7, "zero": 5, "two": 0}[mode]
                )
