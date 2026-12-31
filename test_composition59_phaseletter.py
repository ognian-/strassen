"""Independent physical paths and compatibility checks for the delayed clients."""

import json
from itertools import combinations
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftyseven.pending import Chart, G, L, liv, locked
from composition.fortyseven.common import past


def shortest(chart, data, start):
    best = [start] + [{} for _ in data]
    for i in range(len(data)):
        for s, z in best[i].items():
            for j, t in enumerate(chart.A[s]):
                for w in [1, 2] if chart.mixed else [1]:
                    if i + w <= len(data):
                        v = z + len(
                            liv.word(
                                chart.S[s][1], chart.mixed, tuple(data[i : i + w]), j
                            )
                        )
                        best[i + w][t] = min(v, best[i + w].get(t, 10000))
    return best[-1]


class PhaseTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ARCHIVE / "phaseletter.json").read_text())

    def test_prefix(self):
        for k, r in past(58, "previewphase")["prices"].items():
            t = self.data[k]
            C = Chart(L if k.startswith("line") else G, k.endswith("mixed"))
            a, b, _ = r["reset"]
            s = shortest(C, a, {0: 0})
            for key, tail in [("short", b[:-1]), ("bits", b), ("high", [*b, 255])]:
                if key in t:
                    lengths = [
                        1 + min(shortest(C, tail, x).values())
                        for x in (s, {0: min(s.values())})
                    ]
                    self.assertEqual(list(map(len, t[key])), lengths)
            heads = r["last"]["heads"]
            good = [
                q
                for q in range(8)
                if all(x.startswith(locked(min(heads, key=len), q)) for x in heads)
            ]
            self.assertEqual(t["good"], good)

    def test_compatibility(self):
        for k, t in self.data.items():
            results = {
                (i, j): set(combinations(range(8), 2))
                for i in range(2)
                for j in range(2)
            }
            for n, B, u, c in t["contracts"]:
                later = []
                now = []
                for z, bits in enumerate(t["bits"]):
                    for j in range(min(B - z, n // 2) + 1):
                        raw = len(bits) + 10 * n - j
                        bill = 2 * raw + u * z + c * j
                        elig = [
                            z + j < B and (raw + v) % 8 in t["good"] for v in range(8)
                        ]
                        later.append([bill + 2 - 2 * a for a in elig])
                        now.extend(
                            [[bill + 2] * 8, [bill if a else 10**5 for a in elig]]
                        )
                best = list(map(min, zip(*later, strict=True)))
                for (i, d), pairs in results.items():
                    costs = (later, now)[i]
                    pairs.difference_update(
                        [
                            (a, b)
                            for a, b in pairs
                            if not any(
                                row[a] <= best[a] + d and row[b] <= best[b] + d
                                for row in costs
                            )
                        ]
                    )
            for (i, d), pairs in results.items():
                from_masks = {
                    p
                    for q in t["blocks"][i][d]
                    for p in combinations([r for r in range(8) if q >> r & 1], 2)
                }
                self.assertEqual(pairs, from_masks)
            if k.endswith("mixed"):
                self.assertFalse(results[1, 1])
                self.assertFalse(results[0, 0])
                dist = 4 if k == "line_mixed" else 1
                self.assertEqual([b - a for a, b in results[0, 1]], [dist] * 4)

    def test_open_cut(self):
        for k, i, j in [("line_mixed", 7, 1), ("square_mixed", 4, 0)]:
            _, x, y = self.data[k]["crossing"][0]
            self.assertEqual(x[i] - y[i], 4)
            self.assertEqual(x[j], y[j])
