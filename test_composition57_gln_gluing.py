from unittest import TestCase

from composition.lvii_pilot.gln import gluing as g
from composition.lvii_pilot.gln.polar import count


class GluingTests(TestCase):
    def test_traces(self):
        for p, pair in (
            (7, [96, 66]),
            (13, [258, 234]),
            (19, [672, 672]),
            (643, [425184] * 2),
        ):
            data = g.traces(p)
            self.assertEqual(data["Kummer"], pair)
            self.assertEqual(data["sign"], 1 if p == 643 else -1)
        self.assertEqual(g.traces(643)["covered"], -44)
        t = g.traces(19)
        raw = count(g.branches(19, 7, 5, 10)["roots"], 19)
        self.assertEqual((raw["a"], t["covered"], raw["b"]), (-4, 4, 6))
        self.assertEqual(raw["b"], t["b"])

    def test_curve(self):
        self.assertEqual(len(g.identities()), 4)
        w = g.witness(19)
        self.assertEqual(w["labels"]["g"], [2, 18, 4, 1, 17])
        self.assertEqual(w["reduced"], {"D": [10, 15, 1], "V": [6, 7], "Z": 7})
        self.assertEqual(w["quartic"]["point"], [16, 1, 11, 15, 14, 0])
        self.assertEqual(w["translations"]["first_only"][-1]["Z"], 8)

    def test_glue(self):
        w = g.witness(643)
        self.assertEqual(w["reduced"], {"D": [11, 102, 1], "V": [160, 163], "Z": 482})
        self.assertEqual(w["quartic"]["point"], [99, 628, 297, 574, 610, 364])
        for h in ("PQ", "RS", "both_inverted"):
            self.assertEqual(w["translations"][h][-1], w["reduced"])
        self.assertEqual(w["translations"]["wrong_sign"][-1]["Z"], 271)
        with self.assertRaises(AssertionError):
            g.reduce_class(643, 12, (3, 630), (2, 640))
