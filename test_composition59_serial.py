"""Independent positive and negative signed path controls on a short DAG."""

import json
from itertools import product
from pathlib import Path
from struct import pack
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine.loops import ledger, o
from composition.fiftynine.tariff538 import HERE


class TestSerial(TestCase):
    def test_population(self):
        D = json.loads((ARCHIVE / "serial.json").read_text())
        self.assertEqual(D["graph"], [1572241, 7512179, 9068, 48, 13507])
        self.assertEqual(D["dates"][8], 1376280)
        self.assertEqual(sum(D["dates"]), sum(D["distances"]))
        self.assertEqual(sum(D["distances"]), D["graph"][0] - 1)
        self.assertEqual(D["strip"][-1][-2:], [-278, -278])
        _, pairs, _, text = o.jobs()
        old = {x for p in pairs[1:311] for x in p}
        self.assertEqual(len(old), 129)
        self.assertTrue(all(len(set(p) - old) == 1 for p in pairs[311:]))
        control = list(map(int, text.splitlines()[-2].split()))[1:]
        self.assertFalse(ledger(control))
        tariff = json.loads((HERE / "_serialfee.json").read_text())
        cost = sum(
            tariff["unit"] - (1 if t > 0 else -1) * tariff["terms"][abs(t) - 1]
            for t in control
        )
        self.assertEqual(cost, 65 * 128)
        self.assertLessEqual(max(map(abs, control)), 310)

    def test_chords(self):
        D = json.loads((ARCHIVE / "tariff538.json").read_text())
        self.assertEqual(D["control"], [130, 31, 2])
        for name, count in (
            ("direct60", 263908),
            ("reverse60", 101486),
            ("reverse61", 503359),
            ("reverse62", 2802930),
        ):
            *rest, row = D[name]
            self.assertEqual(row[:4], ["search", int(name[-2:]), 3, 1])
            self.assertEqual(row[-1], count)
            self.assertEqual(rest[-1][-1], int(name[-2:]) * 128 - 7173)
            self.assertGreaterEqual(row[4], sum(row[5:]))

    def test_cut_on_paths(self):
        # The cheapest path is unbalanced. A balanced path requires making
        # two different choices before a long common section.
        with TemporaryDirectory() as td:
            out = Path(td) / "test"
            tape = Path(td) / "input"
            check_output(
                [
                    "g++",
                    "-std=c++20",
                    "-O1",
                    str(HERE / "_crossing538.cpp"),
                    "-o",
                    str(out),
                ]
            )
            tariff = " ".join(map(str, [50, 2, -5, 5] + [0] * 628)) + "\n"
            for success in [True, False]:
                # Two variable labels on a fork. Keep both signs present in both cases.
                forks = [(1, -1), (2, -2), (2, -1)] + ([(1, -2)] if success else [])
                common = [2, -1] + [3, -3] * 48
                self.assertEqual(
                    sum(not ledger([a, b, *common]) for a, b in forks), int(success)
                )
                merge = len(forks) + 1
                end = merge + len(common)
                arcs = [(j, j + 1, t) for j, t in enumerate(common, merge)]
                for v, (a, b) in enumerate(forks, 1):
                    arcs.extend([(0, v, a), (v, merge, b)])
                tape.write_bytes(
                    pack("5i", 0, end + 1, len(arcs), 0, end)
                    + b"".join(pack("3i", *e) for e in arcs)
                )
                for theta, backwards in product([0, 35, 100], [False, True]):
                    args = [out, tape, str(theta), "3", "1000"]
                    text = check_output(
                        [*args, *(["reverse"] if backwards else [])],
                        text=True,
                        input=tariff,
                    )
                    sides = [
                        list(map(int, r.split()[1:]))
                        for r in text.splitlines()
                        if r.startswith("side ")
                    ]
                    self.assertTrue(sides)
                    self.assertFalse(any(row[1] for row in sides))
                    self.assertEqual(
                        any(row[2] for row in sides), success, (theta, backwards, text)
                    )

    def test_crossing_receipt(self):
        data = json.loads((ARCHIVE / "crossing538.json").read_text())
        self.assertEqual(set(data), {"60", "64"})
        for depth, share, prefixes, suffixes, probes in [
            (60, 43, 73738, 30942, 37710),
            (64, 35, 11122062, 6887919, 7850780),
        ]:
            theta, log = data[str(depth)]
            self.assertEqual(theta, share)
            sides = [row for row in log if row[0] == "side"]
            self.assertEqual(len(sides), 2)
            for direction, row in enumerate(sides):
                self.assertEqual(row[:4], ["side", direction, 0, 0])
                self.assertEqual(row[4], sum(row[5:]))
                self.assertEqual(row[-2], 0)
                self.assertLess(row[-1], 120000000)
            self.assertEqual(sides[0][-3:], [0, 0, prefixes])
            self.assertEqual(sides[1][-3:], [probes, 0, suffixes])
            initial = [row[-1] for row in log if row[0] == "initial"]
            self.assertEqual(initial, [128 * depth - 7173] * 2)
