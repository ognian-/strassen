"""Reuse distances and split prices from the common graph of a rotation."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..campaign20 import ARCHIVE
from ..twenty.rotations import a, jobs


def run(times, inputs):
    panel = []
    for h, p, q, b, c, _ in jobs():
        assert len(b & c) == 29
        panel.append(" ".join(map(str, [p, q, *(b - c), *(c - b), *sorted(b & c)])))
    reference = json.loads((ARCHIVE / "rotations.json").read_text())["records"]
    with TemporaryDirectory() as d:
        exe = a.build(d, "rotations", Path(__file__).parent)

        def work(lines):
            return [
                list(map(int, l.split()))
                for l in check_output([exe], input="\n".join(lines) + "\n", text=True).splitlines()
            ]

        with ThreadPoolExecutor(5) as pool:
            result = sum(pool.map(work, [panel[i : i + 8] for i in range(0, len(panel), 8)]), [])
    records = []
    for row, ref in zip(result, reference, strict=True):
        assert len(row) == 33 and row[-3] == ref[1]
        records.append([row[-3], *[row[i : i + 8] for i in [0, 10, 20]]])
    for i, k in enumerate(
        ["common", "save", "first", "cold_first", "second", "cold_second", "both", "cold_both"]
    ):
        times[k] = sum(row[[-2, -1, 8, 9, 18, 19, 28, 29][i]] for row in result) * 1e-9
    return dict(records=records)
