"""Preserve all the earlier panel bytes when avoiding the historical imports."""

import json
from fractions import Fraction
from pathlib import Path
from unittest import TestCase

from composition.fiftysix._output import render


class Receipt(TestCase):
    def test_completed(self):
        tested = 0
        for archive in (Path(__file__).parent / "artifacts/campaign56").glob("*.json"):
            path = archive.stem
            # Limit the contract to a fixed list of already-frozen LVI panels.
            if path not in {
                "waveblind",
                "frozenpairs",
                "physicalodd",
                "returnlayers",
                "plateaux",
                "crossingdate",
                "wavekeys",
                "adaptivecells",
            }:
                continue
            data = archive.read_text()
            self.assertEqual(render(json.loads(data)) + "\n", data, path)
            tested += 1
        self.assertEqual(tested, 8)
        self.assertEqual(render([Fraction(-1, 3)]), '["-1/3"]')
