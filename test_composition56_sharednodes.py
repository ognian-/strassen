import unittest

from composition.fiftyfive._thirdmark import engine
from composition.fiftysix.sharednodes import case, reverse


class Fees(unittest.TestCase):
    def play(self, x, w, h):
        _, get = engine()
        return case(get, x, w, [0] * 3, h, [0] * 3)

    def test_delivery(self):
        for x, w, h in [(70, "187/28/68", 48), (66, "107/60/01", 12)]:
            v = self.play(x, w, h)
            for i, subset, bill, both in v["sets"]:
                L = v["traces"][i]
                p = w.split("/")
                for j, (a, b) in enumerate([(0, 1), (0, 2), (1, 2)]):
                    matches = [
                        node
                        for node in subset
                        if all(
                            code != int(p[k][depth]) and flag >> k & 1
                            for code, depth, flag in [L[3][node]]
                            for k in (a, b)
                        )
                    ]
                    self.assertEqual(v["gross"][i] - h * min(1, len(matches)), bill[j])
                    self.assertEqual(v["gross"][i] - h * len(matches), both[j])

    def test_changes(self):
        v = self.play(70, "187/28/68", 48)
        self.assertEqual(v["prices"], [590, 590, 590, 589])
        self.assertEqual([x[0] for x in v["portfolios"]], [590, 590, 589])
        q = self.play(66, "107/60/01", 12)
        self.assertEqual(q["prices"], [536, 535, 535, 535])
        self.assertEqual(q["C alone"], 536)
        self.assertEqual(q["one"], [536, 536, 536, 535])

    def test_actual_marks(self):
        actual, control = reverse()
        self.assertEqual(actual[1], [723, 723, 723, 722])
        self.assertEqual(control[1], [950] * 4)
