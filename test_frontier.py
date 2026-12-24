"""Scope-regression tests, separate from the mathematical pilots."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from composition import frontier as f


class Frontier(unittest.TestCase):
    def test_end_disclosure(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = (f.ROOT / "campaign22_plan.md").read_text()
            for name in ("campaign22_plan", "campaign51", "campaign52_plan"):
                (root / f"{name}.md").write_text(data)
            report = root / "campaign52.md"
            tail = (
                "\n"
                + f.DISCLOSURE
                + "\n"
                + "".join(
                    f"\n### {topic}\n\nNone recorded.\n" for topic in f.CATEGORIES
                )
            )
            for bad in (
                "",
                tail + tail,
                tail + "\n## Later\n",
                tail + "\n  # Appendix\n",
                tail.replace("### Technical limitations", ""),
                tail.replace("None recorded.", "", 1),
                tail.replace("None recorded.", "<!-- still missing -->", 1),
                "\n```markdown\n" + tail + "\n```\n",
                "\n~~~~\n" + tail + "\n~~~~\n",
                "\n<!--\n" + tail + "\n-->\n",
            ):
                report.write_text(data + bad)
                with self.assertRaisesRegex(ValueError, "campaign52.md"):
                    f.check(root)
            report.write_text(data + "\n~~~~\n" + tail + "\n~~~~\n" + tail)
            self.assertEqual(f.check(root)[-1][0], report.name)
            retro = root / "campaignR52.md"
            retro.write_text(data)
            with self.assertRaisesRegex(ValueError, "campaignR52.md"):
                f.check(root)
            retro.write_text(data + tail)
            self.assertEqual(f.check(root)[-1][0], retro.name)
            renamed = root / "retrospective.md"
            renamed.write_text(data)
            self.assertEqual(f.check(root, renamed)[-1][0], renamed.name)
            with self.assertRaisesRegex(ValueError, "retrospective.md"):
                f.check(root, renamed, report=True)
            renamed.write_text(data + tail)
            self.assertEqual(f.check(root, renamed, report=True)[-1][0], renamed.name)

    def test_running_register(self):
        baseline = f.identifiers(f.ROOT / "campaign22_plan.md")
        historical = {
            "stock",
            "marks",
            "lifts",
            "jets",
            "pascal",
            "angles",
            "steering",
            "paths",
            "boxes",
            "target-code",
            "eml",
            "faces",
            "harmonics",
            "wire-recovery",
            "clocks",
            "incidence",
            "dispatch",
            "rank-nine",
            "representations",
            "fold",
        }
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
            data += "\n| unrelated | details | values |\n|---|---|---|\n| `value` | example | test |\n"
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
