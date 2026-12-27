"""Independent schedule, readback and cap checks for the six-answer census."""

import json
import unittest
from itertools import product
from pathlib import Path

import numpy as np

from composition.fiftyfive import sixanswers as six
from composition.fiftyfour import _addresses as ad


class Schedule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f = Path(__file__).with_name("artifacts") / "campaign55/sixanswers.json"
        cls.data = json.loads(f.read_text())
        orders, slots = ad.route(7, ad.menu(7, "open"))
        cls.start = orders[-1]
        cls.inv = ad.inverse(7, slots)[1]
        cls.H = ad.panel(7)[1]

    def test_calendar_and_backup_caps(self):
        a = self.data
        self.assertEqual(len(a["nondominated"]), 16)
        self.assertEqual(sum(v for _, v in a["service_histogram"]), 12777649)
        self.assertEqual(a["service_histogram"][0], [3, 1])
        for h, (length, words, reads), caps in [
            a["unrestricted"],
            *a["nondominated"],
            *a["controls"],
        ]:
            self.assertEqual(sum(map(len, words)), length)
            order = self.start.copy()
            rows = []
            for w, questions in zip(words, reads, strict=True):
                for i in (int(x, 16) for x in w):
                    order[i : i + 2] = order[i : i + 2][::-1]
                cyc = order * 2
                legal = {sum(1 << j for j in cyc[i : i + 7]) for i in range(14)}
                self.assertTrue(set(questions) <= legal)
                rows.extend(questions)
            C = self.H[rows] @ self.inv
            costs = (abs(C) == 1).any(axis=0)
            self.assertEqual(h, int((~costs).sum()))
            np.testing.assert_array_equal(np.gcd.reduce(abs(C), axis=0), 1)
            for k, unsolved in enumerate(caps["backup"], 1):
                y = np.array(list(product(range(-k, k + 1), repeat=len(rows))))
                self.assertEqual(unsolved, int((abs(y @ C) != 1).all(axis=0).sum()))
            single = max(
                min(abs(t).max() for t in C if abs(t[j]) == 1)
                for j in np.flatnonzero(costs)
            )
            self.assertEqual(single, len(caps["single"]))

    def test_two_stage_cap(self):
        C = np.tile([[4, 1, 1], [9, 1, 2]], (1, 143))
        cap = six.price(C, [[0, 1]])[0]
        self.assertEqual(cap["backup"], [143, 0])
        for k, r in enumerate(cap["all"], 1):
            arr = np.array(list(product(range(-k, k + 1), repeat=2))) @ C
            z = arr[abs(arr).max(axis=1) <= k]
            self.assertEqual(r, int((abs(z) != 1).all(axis=0).sum()))
