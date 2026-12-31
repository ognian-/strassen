"""Behavior of the three-date policy on the physical views."""

from unittest import TestCase

from composition.fiftynine.turnthree import serve
from composition.fiftyseven.movement import read


class TestThird(TestCase):
    def test_receipts(self):
        for known, slot, N, H in read("turnthree", 59):
            self.assertEqual(
                N["ordinary"] + N.get("certified", 0), 64 * (3 if slot else 5)
            )
            self.assertLessEqual(H["ordinary"][0], 8)
            self.assertLessEqual(H["noisy"][0], 9 if known else 12)

    def test_proper_population(self):
        for w, b, _ in read("hubreads", 54)["masks"]:
            sel = 1 - (w & 1)
            y = (w & 1) + ((w >> 2) & 2) + 4 * ((w >> (4 + 4 * sel)) & 15)
            for slot in (False, True):
                p = int(bool(y & 12)) | (int(bool(y & 48)) << 1)
                for post in (p, p ^ 2):
                    a, t, r = serve(y, slot, None, post, -1)
                    self.assertEqual(a, b)
                    self.assertTrue(t <= 8 or r == 1 and p != post)
