"""Scope-regression tests, separate from the mathematical pilots."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from composition import frontier as f


class Frontier(unittest.TestCase):
    def test_running_register(self):
        baseline = f.identifiers(f.ROOT / "campaign22_plan.md")
        historical = set(
            """stock marks lifts jets pascal angles steering paths boxes target-code
            eml faces harmonics wire-recovery clocks incidence dispatch rank-nine representations fold""".split()
        )
        self.assertTrue(
            baseline.issuperset(
                historical | set(f.PANELS) | {"exchange", "packing", "phase", "witness"}
            )
        )
        self.assertEqual(f.check()[0][1], 15)

    def test_future_additions_survive(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp).resolve()
            data = (f.ROOT / "campaign22_plan.md").read_text()
            expanded = data.replace(
                "| `harmonics`", "| `extra` | new question | new test |\n| `harmonics`"
            )
            data += (
                "\n| unrelated | details | values |\n|---|---|---|\n| `value` | example | test |\n"
            )
            (directory / "campaign22_plan.md").write_text(data)
            (directory / "campaign22.md").write_text(expanded)
            (directory / "campaign23_plan.md").write_text(data)
            with self.assertRaisesRegex(ValueError, "omits extra"):
                f.check(directory)
            (directory / "campaign23_plan.md").write_text(expanded)
            self.assertEqual(f.check(directory)[-1][-1], 0)
            draft = directory / "draft.md"
            draft.write_text(expanded.replace("| `harmonics`", "| `digits`"))
            with self.assertRaisesRegex(ValueError, "repeats digits"):
                f.check(directory, draft)
            draft.write_text(expanded.replace("| `harmonics`", "| `other`"))
            with self.assertRaisesRegex(ValueError, "omits harmonics"):
                f.check(directory, draft)
