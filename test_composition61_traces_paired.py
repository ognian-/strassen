import json
import unittest

from composition.sixtyone.traces import HERE
from composition.sixtyone.traces_paired import SLOTS, divisor_gain, phase_test


class PairedScrollTest(unittest.TestCase):
    def test_calendar(self):
        data = phase_test()
        self.assertEqual(len(SLOTS), 10)
        self.assertEqual(data["bonus"], 23)
        self.assertEqual(sum(data["gains"]), data["bonus"])
        self.assertEqual(data["all_zero"], -12)
        self.assertEqual(
            [x["scores"] for x in data["orientation_controls"]],
            [(23, -11), (-11, 23), (6, 6)],
        )
        self.assertEqual(data["determinant"], 1)

    def test_divisor(self):
        self.assertEqual(divisor_gain(18), [90, 35])
        data = json.loads((HERE / "traces_paired.json").read_text())
        self.assertEqual(data["slack"], 9)
        self.assertEqual(data["mean"], 8685)
        self.assertEqual(data["marked"], 8662)
        self.assertEqual(data["ambient_residues"][1], 27)
        for column in data["transverse"] + data["transposed"]:
            self.assertEqual(column["ranks"][-1], 87)
            self.assertEqual(sum(column["unit_ranks"]), 87)
