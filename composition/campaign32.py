"""Reproduce one Campaign XXXII panel, keeping measurements separate."""

import argparse
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json
from .campaign28 import render

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign32"
PANELS = (
    "nine",
    "lower",
    "forced",
    "replay",
    "fourth",
    "coupled",
    "third",
    "windows",
    "policies",
    "net",
    "rays",
    "clocks",
    "schedules",
    "peak",
    "deadlines",
    "steering",
    "stems",
    "named",
    "interfaces",
    "contexts",
    "display",
    "temporal",
    "angles",
    "attachments",
    "dictionary",
    "digits",
    "disclosure",
    "eml",
    "fold",
    "jones",
    "knots",
    "policies_check",
    "marks",
    "optics",
    "packing",
    "pascal",
    "ranks",
    "rdic",
    "returns",
    "rotations",
    "routes",
    "sensors",
    "stock",
    "transport",
    "travel",
    "union",
    "variations",
    "versions",
    "walsh",
)


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    module = import_module(".thirtytwo." + panel, package=__package__)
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
