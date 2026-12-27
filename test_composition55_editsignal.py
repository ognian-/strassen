"""Rebuild physical receipts and verify every reported public menu after an edit."""

import json
from itertools import combinations
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.editsignal import STAGES, instance, kernel
from composition.liv_pilot.codes import MESSAGES


def labels(seq):
    roots = {}
    for m in MESSAGES:
        w = "".join(str(m >> int(i) & 1) for i in seq)
        for i, j in combinations(range(11), 2):
            t = w[:i] + w[i + 1 : j] + w[j + 1 :]
            roots.setdefault(t, set()).add(m)
    return roots


class Addresses(TestCase):
    def test_literal(self):
        data = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/editsignal.json").read_text()
        )
        for s, charts in data.items():
            f = labels(s)
            for key, models in charts.items():
                for r in models:
                    p, _, _ = r["size"]
                    for (edit, *aux), high in r["policy"]:
                        for m, c in enumerate(r["colours"]):
                            y = list(f"{m:09b}"[::-1])
                            if key == "physical" and "".join(y) not in f:
                                continue
                            if edit == "alias":
                                y[8] = y[7]
                            if edit == "set":
                                y[aux[0]] = str(aux[1])
                            if edit == "splice":
                                del y[aux[0]]
                                y.append(str(aux[1]))
                            origins = f.get("".join(y), set())
                            q = (p ^ (p & -p)) if high >> c & 1 else (p & -p)
                            self.assertEqual(
                                len(origins), len({v & q for v in origins})
                            )

    def test_linear(self):
        for D, d in (
            ({1, 2, 3}, 2),
            ({1, 3, 7}, 1),
            ({i for i in range(1, 512) if i % 4 != 3}, 8),
        ):
            self.assertEqual(9 - len(kernel(D)), d)

    def test_persistent(self):
        for s in ("01133454430", "01022313324"):
            for stage in range(len(STAGES)):
                _, g, _ = instance(s, stage, True)
                self.assertTrue(
                    any(g[i] >> (i ^ 1 << j) & 1 for i in range(512) for j in range(9))
                )
