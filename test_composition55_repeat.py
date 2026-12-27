"""Replay checks for independent LV archives, including negative controls."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.campaign55 import ORDER, PANELS, REQUIRES
from composition.fiftyfive import _repeat as r


class Evidence(unittest.TestCase):
    def test_recorded_regenerations(self):
        from composition.fiftyfive._observations import all_runs

        check = r.verify()
        self.assertEqual(check["bytewise"], len(PANELS))
        self.assertEqual(len(check["runs"]), 2)
        obs = all_runs()
        self.assertEqual([x["positive_delayed"] for x in obs], [3, 3, 6, 6])
        self.assertEqual([x["positive_by_load"][-1][-1] for x in obs], [1, 1, 2, 0])
        for x in obs:
            self.assertEqual([n for n, _, _ in x["positive_by_load"]], [36, 96, 288])
            self.assertEqual([j for _, j, _ in x["positive_by_load"]], [4, 4, 4])
            self.assertEqual(sum(j for _, _, j in x["positive_by_load"][:-1]), 0)
            a, b, c, d = x["delayed_regret_seconds"]
            self.assertGreater(a, b)
            self.assertLess(d, min(a, b, c))
            for row in x["suffix_milliseconds"]:
                self.assertLess(max(row[5:]), row[0])
                self.assertLess(row[2], min(row[5:]))

    def test_hash_and_inventory(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            payload = {"layout": b"[1, 2]\n"}
            (folder / "layout.json").write_bytes(payload["layout"])
            self.assertEqual(r.compare(folder, payload), r.digest(payload))
            with self.assertRaises(ValueError):
                r.compare(folder, {"layout": b"[1,2]\n"})
            (folder / "extra.json").write_bytes(b"[]")
            with self.assertRaises(ValueError):
                r.compare(folder, payload)

    def test_reject_measurement_corruption(self):
        result = r.snapshots()
        self.assertEqual(len(result), 3)
        for key in r.PHYSICAL:
            x = json.loads(r.read(r.REPLAY, key + ".a"))
            x["total"] = -1
            with self.assertRaises(ValueError):
                r.actual(key, x)
        damaged = json.loads(r.read(r.REPLAY, "quotes.a"))
        damaged["workers"][0][0][-1][3][0][-1] += 1
        with self.assertRaises((ValueError, AssertionError)):
            r.actual("quotes", damaged)

    def test_fresh_times(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            path = folder / "x.time"
            path.write_bytes(b'{"total":2.1,"elapsed":[0,1]}')
            t, f, m = r.check_timings(folder, ["x"], False)
            self.assertFalse(m)
            path.write_bytes(r.canonical(t))
            self.assertEqual((t, f, m), r.check_timings(path, ["x"], True))
            path.write_bytes(b'{"x":{"total":2.1,"elapsed":[-1]}}')
            with self.assertRaises(ValueError):
                r.check_timings(path, ["x"], True)

    def test_dependencies(self):
        self.assertEqual(sorted(ORDER), list(PANELS))
        for name, deps in REQUIRES.items():
            for child in deps:
                self.assertLess(ORDER.index(child), ORDER.index(name))
        self.assertLess(ORDER.index("predecessors"), ORDER.index("paidquestions"))
        self.assertLess(ORDER.index("ulamfreq"), ORDER.index("ulamfields"))
