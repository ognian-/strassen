import json
import unittest

from composition.sixtyone.traces_mixed import (
    HERE,
    STOCKS,
    absolute_determinant,
    marked_columns,
)


class MixedScrollTest(unittest.TestCase):
    def test_calendar(self):
        columns = marked_columns()
        for omitted in range(3):
            rows = [
                x
                for j, k in enumerate(STOCKS)
                for r, x in enumerate(columns[k][j])
                if r != (omitted + j) % 3
            ]
            self.assertEqual(absolute_determinant(rows), 1)
        self.assertEqual(absolute_determinant([rows[0], *rows[:-1]]), 0)

    def test_projected_ranks_and_ambient(self):
        data = json.loads((HERE / "traces_mixed.json").read_text())
        r = data["restriction"]
        self.assertEqual([x[-1] for x in r["simultaneous_ranks"]], [96] * 10)
        self.assertEqual(r["same_label_mixed_quadratic_quotient"], 10)
        self.assertEqual(data["calendar"]["one_family"], [243] * 2)
        self.assertEqual(data["calendar"]["balanced"][1], [1, 107])
        self.assertEqual(data["ambient_residues"][1], 30)
