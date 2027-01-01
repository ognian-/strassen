"""Independent short checks on the LXI signed, dynamical and calendar receipts."""

import json
from itertools import combinations
from pathlib import Path
from unittest import TestCase

BASE = Path(__file__).parent / "artifacts/campaign61"


def load(name):
    return json.loads((BASE / f"waves_{name}.json").read_text())


class Waves(TestCase):
    def test_scored_reversals(self):
        for band in load("field")["windows"]:
            positive = band["radius"] == 14220
            for s in ("1/prime", "2/prime"):
                table = band["scores"][s + "/signed"]
                gap = band["reversals"][s]
                gain = [
                    (2 * b - c) / table["energy"]
                    for b, c in zip(table["cross"], table["charges"], strict=True)
                ]
                for k, delta in enumerate(
                    (gain[3], gain[3] - gain[8], gain[3] - gain[9])
                ):
                    self.assertAlmostEqual(delta, gap["gaps"][k], delta=1e-21)
                    self.assertEqual(delta > 0, positive or not k)
                    # Flipping a subset of rings is at least as favorable iff
                    # the original sum of their cross terms was nonpositive.
                    terms = [r[k] for r in gap["ring_cross"]]
                    sums = [0]
                    for t in terms:
                        sums.extend([u + t for u in sums])
                    count = sum(u <= 0 for u in sums)
                    self.assertEqual(count, gap["at_least"][k])
                    self.assertGreaterEqual(12 * count, len(sums))

    def test_moving_centres(self):
        for n, t in enumerate(load("path"), start=2):
            a, b = t["readouts"]
            self.assertNotEqual(a["velocity"], b["velocity"])
            for p in (a, b):
                self.assertEqual(p["word"].count("A"), p["word"].count("B"))
                for cyclic, s in enumerate(("open", "closed")):
                    v = [complex(*q) for q in p["velocity"]]
                    if not cyclic:
                        v.pop()
                    L = len(v)
                    self.assertEqual(
                        [complex(*q) for q in p[s]],
                        [
                            sum(
                                v[i].conjugate() * v[(i + h) % L]
                                for i in range(L if cyclic else L - h)
                            )
                            for h in range(L)
                        ],
                    )
                    self.assertEqual(a[s], b[s])
            self.assertEqual(
                next(
                    i
                    for i, (u, v) in enumerate(
                        zip(a["transport"], b["transport"], strict=True)
                    )
                    if u != v
                ),
                n,
            )
        for group in load("exact")["groups"]:
            self.assertEqual([k for k, t in enumerate(group) if t["OR_errors"]], [6])
        d = load("dwell")["calibration"]["corrected"]
        self.assertEqual(len(set(d["classes"])), 7)
        self.assertEqual(d["classes"][2], d["classes"][6])
        self.assertEqual((len(d["fixed"]), d["adaptive"][0]), (4, 3))
        c = load("clock")
        self.assertEqual(c["bills"]["history/common"], [2, 26, 33, 6])
        self.assertEqual(c["conflicts"]["history/reset"][-1], 951)

    def test_native_alarms(self):
        from composition.sixtyone.waves_odd import CLASSES, received, replay

        t = load("odd")
        for mode in ("short", "small", "mixed"):
            replay(mode, t[mode])
        shots = t["base"] + t["extras"]
        self.assertEqual((len(shots), max(j for j, _ in shots)), (16, 14))
        codes = [received(shots, x) for x in CLASSES]
        pairs = [(u ^ v).bit_count() for u, v in combinations(codes, 2)]
        self.assertEqual((len(pairs), min(pairs)), (595, 3))
        self.assertEqual(sum(r[2] for r in t["distances"]), len(pairs))
        A = load("gate")["distance prefix suffix"]
        self.assertIn([3, 7, 0], A)

    def test_staged_integer_observers(self):
        a = load("angles")["construction"]
        self.assertEqual(
            (
                int(a["radius_hex"], 16).bit_length(),
                int(a["width_hex"], 16).bit_length(),
            ),
            (8269, 8267),
        )
        self.assertEqual(load("north")[-1]["j k q past"], [154, 126, 11, 293])
        p = load("annuli")["proof"]
        self.assertEqual(min([r[-1] for r in p["eligible"] + p["pairs"]]), 853)
        f = load("bound")
        self.assertEqual(f["comparisons"], 595 * 465)
        self.assertGreater(f["failure"]["denominator"], f["failure"]["numerator"] << 90)
        for t in load("catalan"):
            for kind, b in zip(
                ("first drift", "triple drift"),
                t["drift digits to avoid pair or triple"],
                strict=True,
            ):
                x, y = t[kind]
                self.assertGreater(x << b, y)
                self.assertLessEqual(x << (b - 1), y)
            self.assertEqual(
                t["events [delta*2^50,i,j,denom bits]"][0][-1], t["common"].bit_length()
            )
