"""Replay the three portable Geometry of Context experiments."""

import re
import sys
import unittest
from pathlib import Path
from subprocess import check_output

from composition.fiftyseven import _notices as notices
from composition.fiftyseven import contextdate as cd
from composition.fortyseven.common import past

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "composition/context"


class TestContext(unittest.TestCase):
    def test_pilots(self):
        for folder, sources in (
            ("", ("check",)),
            ("atlas", ("verify",)),
            ("harmonics", ("verify", "examples", "binary")),
            ("driver", ("pilot",)),
        ):
            with self.subTest(folder=folder):
                path = BASE / folder
                transcript = "".join(
                    check_output(
                        [sys.executable, "-B", f"{name}.py", ROOT], cwd=path, text=True
                    )
                    for name in sources
                )
                self.assertEqual(transcript, (path / "checks.txt").read_text())

    def test_register(self):
        def ids(path):
            return re.findall(r"^\| `([a-z0-9-]+)` \|", path.read_text(), re.MULTILINE)

        index = ids(BASE / "driver/frontier.md")
        self.assertEqual(len(set(index)), 57)
        self.assertCountEqual(index, ids(BASE.parent / "campaign57_plan.md"))

    def test_protection(self):
        a = past(57, "contextdate")
        self.assertEqual(
            [a["by_size"][str(k)]["last_free"] for k in range(10)],
            [6, 6, 5, 4, 3, 0, 0, 0, 0, 9],
        )
        self.assertEqual(a["products"]["oblique"], [[23, 225], [24, 675]])
        self.assertEqual(a["products"]["antipodal"], [[23, 450], [24, 450]])
        self.assertEqual(a["adjacent"], [[2, "abcdeg", "abcdg", "bcdeg", "ai", 7, 8]])

    def test_messages(self):
        rows = past(57, "notices")["minimum_prefix_menus"]
        self.assertEqual([t[0] for t in rows], [1, 2, 2, 2, 3, 4, 6])
        for k, (count, entries, _) in enumerate(rows):
            self.assertEqual(len(entries), count)
            choices = [cd.mask(ord(x) - 97 for x in t) for t in entries]
            self.assertTrue(all(x.bit_count() == k for x in choices))
            for s in cd.SETS:
                self.assertEqual(min(cd.price(s, p) for p in choices), cd.price(s))
        self.assertEqual(len(set(notices.NEEDS)), 19)

    def test_progressive(self):
        data = past(57, "stagednotice")
        self.assertEqual(len(data["start_menus"]), 57)
        self.assertTrue(all(x[2] == 7 for x in data["start_menus"]))
        self.assertEqual(data["minimum"], 7)
        self.assertEqual(list(map(len, data["stages"])), [2, 3, 4, 7])
        for a, b in zip(data["stages"], data["stages"][1:]):
            self.assertTrue(all(any(set(p) < set(q) for p in a) for q in b))
        for s in cd.SETS:
            self.assertEqual(
                min(
                    cd.price(s, cd.mask(ord(x) - 97 for x in p))
                    for p in data["stages"][-1]
                ),
                cd.price(s),
            )

    def test_hidden_phase_change(self):
        # q=(-3+4i)/5, represented by 5 times each phase.
        for phases, dets in [
            ([(5, 0), (0, 5), (-3, 4)], [25, 20, 15]),
            ([(5, 0), (0, 5), (-5, 0)], [25, 0, 25]),
        ]:
            self.assertEqual(
                [a * d - b * c for (a, b), (c, d) in cd.combinations(phases, 2)], dets
            )


if __name__ == "__main__":
    unittest.main()
