from unittest import TestCase

from composition.fiftyseven import readings as r
from composition.fortyseven.common import past


class Markers(TestCase):
    def test_times(self):
        data = past(57, "readings")
        self.assertEqual(len(data["earlier"]), 5)
        for _, exterior, classes in data["earlier"]:
            self.assertEqual(exterior, [1, 0, 0])
            self.assertEqual(classes, [2, [1, 1]])
        for key, n, parts in (
            ("edits", 240, [8] * 6),
            ("signed", 120, [1] * 4 + [6] * 4),
        ):
            case = data[key]
            self.assertEqual(case["joint"]["switch"], [n])
            self.assertEqual(case["joint"]["both"][1], parts)
            self.assertEqual(case["classes"]["frozen"], [])
            self.assertEqual(case["classes"]["swaps"], 15 if key == "edits" else 20)
            for x in [case["classes"], case.get("at_four", case.get("full"))]:
                self.assertIsNone(x["cyclic"][0])
                self.assertEqual([a[:2] for a in x["cyclic"][1:3]], [[3, 8]] * 2)
                self.assertEqual(
                    x["cyclic"][3][:2], [2, 4 if x == case.get("full") else 12]
                )

    def test_cycle(self):
        for a, b in (("012345", "234501"), ("AaBbDCcd", "BbDCcdAa")):
            self.assertEqual(r.order_mark(a, a, 2, 0), r.order_mark(b, b, 2, 0))
            self.assertNotEqual(r.order_mark(a, a, 2, 1), r.order_mark(b, b, 2, 1))
        data = past(57, "readings")
        self.assertEqual(data["signed"]["incidence"]["A"], [0, 1])
        self.assertEqual(data["signed"]["incidence"]["b"], [-1, 0])
