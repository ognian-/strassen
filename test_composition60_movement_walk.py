"""Reprice the new order including setup and all four leaves."""

import json
from pathlib import Path
from unittest import TestCase

from composition.fiftynine.spiralwalk import play, repair


def record(name):
    return json.loads(
        Path("artifacts/campaign60/movement_" + name + ".json").read_text()
    )


class Leaf(TestCase):
    def test_bill(self):
        old = record("walk")
        assert old["equal"] == []
        for v in record("switch")["full"]:
            path, cost = play(1653, v["labels"])
            self.assertEqual((cost, *repair(1653, path)), (1012, 911, 79, 43, 75, 39))
            self.assertEqual(v["charges"][4:], old["charges"][0][4:])
            self.assertEqual(
                v["bill"],
                14554010728 - sum(old["charges"][0][:2]) + sum(v["charges"][:2]),
            )

    def test_splits(self):
        v = record("pilots")
        self.assertEqual(sum(r[1] for r in v["pilots"]), 1358)
        self.assertEqual(sum(r[1] for r in v["split"][-1]), 4446092851200)
        self.assertEqual(len({play(1653, r[2]) for r in v["split"][-1]}), 1)
