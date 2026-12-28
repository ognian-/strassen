"""Reconstruct the physical observations independently from the archived margins."""

import unittest
from unittest.mock import patch

from composition.fiftysix import angleseries as new
from composition.fortyseven.common import past


class TestAngleSeries(unittest.TestCase):
    def test_population(self):
        z = past(56, "angleseries")
        w = new.cohort()
        self.assertEqual(len({tuple(v) for _, v in w}), 88)
        self.assertEqual([list(t) for t in w[56:]], z["draws"])
        self.assertEqual([w[56][0], w[-1][0]], [0, 44])
        self.assertEqual(z["controls"], past(55, "sectorside")["fees"])

    def test_order(self):
        z = past(56, "angleseries")
        old = z["ordered"][:64]
        self.assertEqual(list(map(len, old[34][1])), list(map(len, old[35][1])))
        self.assertNotEqual(old[34][1], old[35][1])
        with patch.object(new.lv._angles, "choices", return_value=new.cohort()):
            for (j, margin), (h, words) in zip(
                z["scores"], z["ordered"][64:], strict=True
            ):
                self.assertEqual(j, h)
                out = [[] for _ in range(5)]
                self.assertEqual(sum(len(s) for _, _, s in margin), 38)
                for (_, _, s), (_, rows) in zip(
                    margin, new.lv.sectors.read(j), strict=True
                ):
                    for x, (_, (kind, p)) in zip(s, rows, strict=True):
                        if kind == ((3, 0), (2, 0)):
                            out[p].append((x > 0) - (x < 0))
                self.assertEqual(out, words)
                self.assertEqual(sum(map(len, out)), 14)
