"""Reproduce one Campaign XXXI panel, keeping measurements separate."""

import argparse
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json
from .campaign28 import render

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign31"
PANELS = (
    "nine",
    "lower",
    "forced",
    "replay",
    "fourth",
    "fox",
    "pencil",
    "net",
    "clocks",
    "walsh",
    "rotations",
    "angles",
    "attachments",
    "dictionary",
    "digits",
    "disclosure",
    "eml",
    "fold",
    "jones",
    "knots",
    "marks",
    "matrix",
    "coupled",
    "optics",
    "packing",
    "pascal",
    "windows",
    "policies",
    "ranks",
    "rdic",
    "returns",
    "routes",
    "schedules",
    "joint",
    "sensors",
    "steering",
    "stock",
    "transport",
    "travel",
    "union",
    "variations",
    "versions",
)


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    module = import_module(".thirtyone." + panel, package=__package__)
    return module.run(times, inputs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=PANELS)
    parser.add_argument(
        "--inputs",
        type=Path,
        default=ARCHIVE,
        help="read the prerequisite panels from this directory",
    )
    parser.add_argument("--seconds", type=Path)
    opt = parser.parse_args()
    times = {}
    start = perf_counter()
    report = run(opt.panel, times, opt.inputs)
    times["total"] = perf_counter() - start
    print(render(report))
    if opt.seconds:
        opt.seconds.write_text(report_json(times) + "\n")


if __name__ == "__main__":
    main()
