import unittest
from fractions import Fraction as Q

from composition.fiftyfour.common import past
from composition.fiftysix.repeatflag import send, tariff


class TestRepeat(unittest.TestCase):
    def test_loss(self):
        calls = [(x, 0, 0) for x in [0, 0, 1, 1, 1, 0]]
        self.assertEqual(send(calls, 2, "none"), [2, 1, 3])
        self.assertEqual(send(calls, 2, "hint"), [3, 1, 2])

    def test_envelope(self):
        self.assertEqual(
            tariff({"a": (Q(0), 3), "b": (Q(1), 1)})[1], ["1/2", "3/2", ["a", "b"]]
        )

    def test_bills(self):
        r = past(56, "repeatflag")
        prior = past(55, "privatelatch")
        for mode, losses in r["trials"].items():
            for loss, orders in losses.items():
                for j, q in enumerate(orders):
                    trial = prior[mode][loss][j]
                    for fee in ("repeat", "poll"):
                        for t, price, tags in q[fee]:
                            costs = {
                                "no_latch": min(
                                    Q(v["prefix"]) for v in trial["plain"].values()
                                )
                            }
                            for k, v in trial["private"].items():
                                count = v["reuse"] if fee == "repeat" else v["checks"]
                                costs[k] = Q(v["pulse"]) + count * Q(t)
                            self.assertEqual(min(costs.values()), Q(price))
                            self.assertEqual(
                                sorted(k for k, n in costs.items() if n == Q(price)),
                                tags,
                            )
