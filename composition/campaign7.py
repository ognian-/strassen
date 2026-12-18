"""Print a deterministic Campaign VII report with optional separate timings."""

import argparse
import os
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json
from .seven import boxes, dense, execution, fibres, forest, geometry, trees, windows

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign7"


PANELS = ("matrix", "contact", "compiler", "trees", "geometry", "dense", "boxes", "execution")


def run(panel, times, inputs=ARCHIVE, evidence=None):
    if panel == "matrix":
        return windows.run()
    if panel == "contact":
        return fibres.run()
    if panel == "compiler":
        return forest.run(times)
    if panel == "trees":
        return trees.run(times)
    if panel == "geometry":
        return geometry.run(inputs, evidence)
    if panel == "dense":
        return dense.run(inputs, times)
    if panel == "boxes":
        return boxes.run(inputs, times)
    if panel == "execution":
        return execution.run(times)
    raise ValueError(panel)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=PANELS)
    parser.add_argument("--inputs", type=Path, default=ARCHIVE)
    parser.add_argument("--evidence", type=Path, default=os.environ.get("COMPOSITION_WORK2"))
    parser.add_argument("--seconds", type=Path)
    args = parser.parse_args()
    times = {}
    start = perf_counter()
    report = run(args.panel, times, args.inputs, args.evidence)
    times["total"] = perf_counter() - start
    print(report_json(report))
    if args.seconds:
        args.seconds.write_text(report_json(times) + "\n")


if __name__ == "__main__":
    main()
