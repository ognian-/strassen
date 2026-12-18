"""Reproduce one Campaign X panel, keeping measurements separate."""

import argparse
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign10"
PANELS = (
    "strata",
    "planes",
    "sample",
    "lines",
    "matrix",
    "compiler",
    "transport",
    "walsh",
    "cuts",
    "retry",
    "audit",
    "execution",
    "primes",
    "digits",
)


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    name = {
        "retry": "walsh",
        "audit": "walsh",
        "cuts": "walsh",
        "strata": "matrix",
        "planes": "matrix",
        "lines": "matrix",
        "sample": "matrix",
    }.get(panel, panel)
    module = import_module(".ten." + name, package=__package__)
    return getattr(module, panel if panel != name else "run")(times, inputs)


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
    print(report_json(report))
    if opt.seconds:
        opt.seconds.write_text(report_json(times) + "\n")


if __name__ == "__main__":
    main()
