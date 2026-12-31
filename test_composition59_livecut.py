import unittest

from composition.fiftynine import livecut as c


class Local(unittest.TestCase):
    def test_degree(self):
        D = c.original()
        self.assertEqual(D["top"], 4)
        w = next(t for t in D["cases"] if t[0] == 92)
        self.assertEqual(w[3][1:][0], [92])
        self.assertEqual(w[3][-1], -11)

    def test_current(self):
        for v in c.old(55, "contingent")["examples"]:
            d = c.live(v)
            self.assertEqual(sum(d["enable"]), -1)
            for i, side in enumerate(d["ranks"]):
                v0 = v["bills"][:8]
                a = v["actual_bills_by_rank"]
                for x, w in side["curve"]:
                    self.assertEqual(sum(q for j, q in w), 255)
                    self.assertEqual(
                        x,
                        sum(
                            (a[t][j] - v0[t]) * (-1) ** (3 + i - t.bit_count())
                            for j, q in w
                            for t in range(8)
                            if q >> t & 1
                        ),
                    )
                self.assertGreaterEqual(
                    side["curve"][-1][0], d["fixed"][i]["curve"][-1][0]
                )
