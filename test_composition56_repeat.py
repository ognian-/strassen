"""LVI replay, including explicit omissions and corrupted evidence."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from composition.campaign56 import ORDER, PANELS, REQUIRES
from composition.fiftysix import _repeat as r


class Evidence(unittest.TestCase):
    def test_receipt_and_physical_witnesses(self):
        check = r.verify()
        single = set(check["single"])
        self.assertEqual(check["panels"], len(PANELS))
        self.assertEqual(check["bytewise"], len(PANELS) - len(single))
        self.assertEqual(
            [x["count"] for x in check["runs"]], [len(PANELS), check["bytewise"]]
        )
        self.assertEqual(check["runs"][0]["archive"], check["archive"])
        self.assertEqual(set(check["physical"]), set(r.PHYSICAL))
        for name, codes in check["physical"].items():
            self.assertEqual(len(set(codes)), 1 if name in single else 2)
        original = json.loads((r.VERIFY / "a.json").read_bytes())["menuclock"]
        fingerprint = r.actual("menuclock", original)
        self.assertEqual(check["physical"]["menuclock"][0], fingerprint)
        original["total"] += 1
        self.assertEqual(fingerprint, r.actual("menuclock", original))
        original["workers"][0][0][-1][3][0][-1] += 1
        with self.assertRaises((ValueError, AssertionError)):
            r.actual("menuclock", original)

    def test_topological_order(self):
        self.assertEqual(sorted(ORDER), list(PANELS))
        for name, deps in REQUIRES.items():
            for child in deps:
                self.assertLess(ORDER.index(child), ORDER.index(name))
        self.assertLess(ORDER.index("tripleclock"), ORDER.index("sidebill"))
        self.assertLess(ORDER.index("lastowners"), ORDER.index("frontbounds"))


class SmallRuns(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.a, self.b, self.archive, self.evidence = [
            root / n for n in ("A", "B", "archive", "evidence")
        ]
        self.folders = [self.a, self.b]
        self.enterContext(
            patch.multiple(
                r,
                VERIFY=self.evidence,
                ARCHIVE=self.archive,
                PANELS=("source", "target"),
                REQUIRES={"target": ("source",)},
                PHYSICAL=(),
            )
        )
        for i, folder in enumerate([self.a, self.b, self.archive]):
            folder.mkdir()
            for name in r.PANELS:
                (folder / f"{name}.json").write_bytes(b"[1, 2]\n")
                if folder != self.archive:
                    (folder / f"{name}.time").write_bytes(
                        r.canonical({"total": float(i + 1), "step": [1, 2.0]})
                    )

    def test_complete_comparison_is_read_only(self):
        self.assertEqual(r.verify(self.folders)["bytewise"], 2)
        self.assertFalse(self.evidence.exists())
        for paths in [[self.a], [self.b, self.b], [self.a, self.b, self.a]]:
            with self.assertRaises(ValueError):
                r.verify(paths)
        with self.assertRaises(ValueError):
            r.verify(record=True)

    def test_single_only_by_explicit_recording(self):
        for suffix in ("json", "time"):
            (self.b / f"target.{suffix}").unlink()
        for opts in (
            {},
            {"record": True},
            {"single": ["target"]},
            {"record": True, "single": ["source"]},
            {"record": True, "single": ["target", "target"]},
            {"record": True, "single": ["unknown"]},
        ):
            with self.assertRaises(ValueError):
                r.verify(self.folders, **opts)
        self.assertFalse(self.evidence.exists())
        observed = r.verify(self.folders, record=True, single=["target"])
        self.assertEqual(observed, r.verify())
        self.assertEqual(observed["single"], ["target"])
        self.assertEqual(observed["bytewise"], 1)
        self.assertEqual(observed["runs"][1]["count"], 1)
        self.assertNotEqual(
            observed["runs"][0]["archive"], observed["runs"][1]["archive"]
        )
        b = json.loads((self.evidence / "b.json").read_bytes())
        self.assertEqual(set(b), {"source"})
        b["target"] = b["source"]
        (self.evidence / "b.json").write_bytes(r.canonical(b))
        with self.assertRaises(ValueError):
            r.verify()

    def test_no_hidden_or_corrupt_records(self):
        with self.assertRaises(ValueError):
            r.verify(self.folders, record=True, single=["target"])
        for name in ("extra.json", "extra.time"):
            p = self.b / name
            p.write_bytes(b"{}")
            with self.assertRaises(ValueError):
                r.verify(self.folders)
            p.unlink()
        (self.b / "source.json").write_bytes(b"[1,2]\n")
        with self.assertRaises(ValueError):
            r.verify(self.folders, record=True)
        self.assertFalse(self.evidence.exists())

    def test_bad_clocks_or_copies(self):
        p = self.b / "source.time"
        for value in (0, -1, True, "oops", float("inf"), 1.0):
            p.write_text(json.dumps({"total": value, "step": [1, 2.0]}))
            with self.assertRaises(ValueError):
                r.verify(self.folders)
        for step in ([-1, 2.0], [1, 2], [1], [1, float("nan")]):
            p.write_text(json.dumps({"total": 2.5, "step": step}))
            with self.assertRaises(ValueError):
                r.verify(self.folders)
        with (
            patch.object(r, "PHYSICAL", ("source",)),
            patch.object(r, "actual", return_value="same"),
        ):
            p.write_bytes(r.canonical({"total": 3.0, "step": [1, 2.0]}))
            with self.assertRaisesRegex(ValueError, "Repeated physical"):
                r.verify(self.folders)

    def test_binds_archive_and_timing_inventory(self):
        observed = r.verify(self.folders, record=True)
        self.assertEqual(observed, r.verify())
        for p, data in [
            (self.archive / "target.json", b"[1,2]\n"),
            (
                self.evidence / "a.json",
                r.canonical({n: {"total": 7.0, "step": [1, 2.0]} for n in r.PANELS}),
            ),
        ]:
            old = p.read_bytes()
            p.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "Comparison receipt"):
                r.verify()
            p.write_bytes(old)
