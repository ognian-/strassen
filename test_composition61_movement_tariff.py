"""Verify actual policies independent of the C++ feasibility search."""

import json
from unittest import TestCase

from composition.fiftyseven.rightsets import read
from composition.sixtyone import movement_tariff as t


class TestTariff(TestCase):
    def test_decisions(self):
        data = read("movement_tariff", 61)
        models = {
            name: {(tuple(h), k, b, e): (i, m) for k, b, e, i, m, *h in records}
            for name, records in data["policies"].items()
        }
        check = json.loads(json.dumps(t.verify(models)))
        for key, row in check.items():
            self.assertEqual(row, data[key])
        self.assertEqual([x for x in check["leaves"] if x[1]], [[27, 1, 4381696]])
        physical = data["archive"]["physical"]
        for tape in data["tapes"]:
            mark, opening, reverse, reply = tape[:4]
            self.assertEqual(
                t.physical(physical, models, mark, opening, reverse, reply), tape
            )
            self.assertEqual(tape[4], 29 if mark is None else 27)

    def test_classification(self):
        d = read("movement_tariff", 61)
        self.assertEqual(d["test"], [[29, 2, 1, 3178], [25, 3, 0, 6951]])
        for idle in (0, 1):
            self.assertEqual(
                [r[1:4] for r in d["one"] if r[0] == idle and all(r[4:6])],
                [[10, 9, 0]],
            )
        self.assertEqual(d["archive"], read("movement_cohort2", 60)["archive"])
        self.assertEqual(len(d["post"]), 654)
