"""Campaign LIV replay controls and a separate calculation from raw worker calls."""

import json
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign54 import ARCHIVE, PANELS
from composition.fiftyfour import _repeat as audit
from composition.fiftyfour import _repeat_physical as physical

A, B = (audit.VERIFY / d for d in ("a", "b"))


def read(folder, name):
    return json.loads((folder / (name + ".json")).read_bytes())


class TestReplay(TestCase):
    def test_receipt(self):
        report = audit.verify((A, B), saved=True)
        self.assertEqual(report["panels"], len(PANELS))
        self.assertEqual(report["bytewise"], len(PANELS) - 7)
        passes = [
            report["first"],
            report["repeat"],
            *(r["metrics"] for r in report["runs"]),
        ]
        self.assertEqual([r["calendar_wins"] for r in passes], [53, 53, 53, 56])
        self.assertEqual([r["early_wins"]["sorted"][0] for r in passes], [14, 5, 10, 0])
        for r in passes:
            self.assertEqual(r["display_correct"], [36, 36, 27, 27])
            self.assertEqual(r["calendar_group_wins"], 4)
            self.assertEqual(r["cache_wins"], [0, 0])

    def test_hybrid_directory(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in PANELS:
                source = A if name in audit.MEASURED else ARCHIVE
                file = name + ".json"
                (root / file).symlink_to(source / file)
            # Even a time receipt for a panel must not relax its output test.
            file = root / "centroid.json"
            file.unlink()
            with self.assertRaisesRegex(ValueError, "missing .*centroid"):
                audit.verify([root])
            file.write_text("[]")
            with self.assertRaisesRegex(ValueError, "Changed bytes .*centroid"):
                audit.verify([root])

    def test_timing_derived_fields(self):
        samples = read(audit.REPEAT, "centroid")
        samples["barrier"]["cpu"][0] += 0.01
        with self.assertRaisesRegex(ValueError, "medians"):
            audit.timing("centroid", samples)
        reference = read(audit.REPEAT, "slices")
        samples = read(audit.REPEAT, "slices")
        samples["1024"][1] += 1
        with self.assertRaisesRegex(ValueError, "proof count"):
            audit.timing("slices", samples, reference)
        for value in (0, -1, float("nan"), float("inf"), False):
            with self.assertRaises(ValueError):
                audit.timing("spr", {"total": value})

    def test_measured_changes(self):
        stable = physical.checked(ARCHIVE)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in audit.MEASURED:
                file = name + ".json"
                (root / file).write_bytes((A / file).read_bytes())
            # A different measured clock is legal. A different miss count is not.
            stream = read(A, "chartstream")
            stream["rows"][0][2][0] += 1
            (root / "chartstream.json").write_text(json.dumps(stream))
            audit.compare_physical(root, stable)
            stream["rows"][0][1][stream["fields"].index("misses")] += 1
            (root / "chartstream.json").write_text(json.dumps(stream))
            with self.assertRaisesRegex(ValueError, "counters"):
                audit.compare_physical(root, stable)
            (root / "chartstream.json").write_bytes(
                (A / "chartstream.json").read_bytes()
            )
            bills = read(A, "lifetimes")
            bills["series"][0][2][0] += 1
            (root / "lifetimes.json").write_text(json.dumps(bills))
            with self.assertRaisesRegex(ValueError, "lifetimes bill"):
                audit.compare_physical(root, stable)

    def test_predictors(self):
        raw = read(A, "direct")
        first = raw["graphs"][0][-1][0][-1][0][1][0][-1][0]
        first[3] = not first[3]
        with self.assertRaisesRegex(ValueError, "pilot"):
            physical.exchange("direct", raw)
        raw = read(A, "restarts")
        raw["workers"][0][-1][3] += 1
        with self.assertRaisesRegex(ValueError, "first sample"):
            physical.display(raw)

    def test_quote_partition(self):
        # Independent calculation. Rebuild predictions directly from the pairs,
        # without calling either billing routine or reading its output.
        passes = []
        for folder in (ARCHIVE, audit.REPEAT, A, B):
            quotes = {}
            for n, start, _, kind, _, fee, _, _, _, worker in read(folder, "restarts")[
                "workers"
            ]:
                load = worker[1]
                diffs = [a - b for a, b, *_ in worker[5]]
                v = (n // 12) * sum(diffs[:12]) - load
                self.assertEqual(v > fee, sum(diffs) > fee + load)
                self.assertEqual(v > fee, n * sum(diffs[12:]) > (n - 12) * (fee + load))
                quotes[n, kind, start] = (v, fee)
            self.assertEqual(len(quotes), 36)
            passes.append(quotes)

        def partitions(x):
            decisions = lambda a, b: tuple(a[k][0] > x * b[k][1] for k in a)
            diagonal = {decisions(a, a) for a in passes}
            rows = [tuple(decisions(a, b) for b in passes) for a in passes]
            columns = list(zip(*rows, strict=True))
            return (
                len(diagonal),
                len(set(rows)),
                len(set(columns)),
                len(set(zip(rows, columns, strict=True))),
            )

        self.assertEqual(partitions(1), (2, 3, 2, 3))
        q = physical.quotes((ARCHIVE, audit.REPEAT, A, B))
        lower = Fraction(q["lower_closed"][0])
        upper = Fraction(q["upper_open"][0])
        self.assertEqual(lower, Fraction(11186780749, 13185129734))
        self.assertEqual(upper, Fraction(2776799888, 2754277553))
        self.assertEqual(partitions(lower), partitions(1))
        self.assertEqual(partitions(lower - Fraction(1, 10**6))[-1], 4)
        self.assertEqual(partitions(upper)[-1], 4)
        self.assertEqual(
            q["varying_signs"],
            [
                [[96, "cold", 96], ["----", "----", "++-+", "----"]],
                [[288, "cold", 0], ["----", "++++", "++-+", "----"]],
            ],
        )
        self.assertEqual(q["calendar_always_wins"], 47)
