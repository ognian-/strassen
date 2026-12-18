"""One Campaign VIII panel per invocation."""

import argparse
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json
from .eight import (
    corrections,
    execution,
    legal,
    matrix,
    pricing,
    sixteen,
    transport,
    yield_check,
)

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign8"


PANELS = {
    "matrix": lambda inputs, times: matrix.run(),
    "transport": lambda inputs, times: transport.run(),
    "compiler": lambda inputs, times: corrections.run(times),
    "legal": lambda inputs, times: legal.run(),
    "sixteen": lambda inputs, times: sixteen.run(),
    "calibration": lambda inputs, times: pricing.run(),
    "execution": execution.run,
    "primes": lambda inputs, times: yield_check.run(times),
}


def run(panel, times, inputs=ARCHIVE):
    return PANELS[panel](inputs, times)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=PANELS)
    parser.add_argument(
        "--inputs", type=Path, default=ARCHIVE, help="directory with calibration.json for execution"
    )
    parser.add_argument("--seconds", type=Path)
    args = parser.parse_args()
    times = {}
    start = perf_counter()
    report = run(args.panel, times, args.inputs)
    times["total"] = perf_counter() - start
    print(report_json(report))
    if args.seconds:
        args.seconds.write_text(report_json(times) + "\n")


if __name__ == "__main__":
    main()
