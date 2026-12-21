"""Reproduce one Campaign XXVIII panel, keeping measurements separate."""

import argparse
import re
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign28"
PANELS = (
    "faces",
    "harmonics",
    "digits",
    "rdic",
    "incidence",
    "union",
    "paths",
    "exchange",
    "transport",
    "paired",
    "lifts",
    "jets",
    "packing",
    "wires",
    "recovery",
    "fox",
    "clocks",
    "phase",
    "variations",
    "representations",
    "boundary",
    "ceiling",
    "domains",
    "coupled",
    "refine",
    "integral",
    "strong",
    "last",
    "residual",
    "finish",
    "equality",
    "closure",
    "pascal",
    "chiral",
    "fibres",
    "comparisons",
    "walsh",
    "rotations",
    "targets",
    "angles",
    "boxes",
    "compiler",
    "order",
    "steering",
    "horizon",
    "dispatch",
    "stock",
    "marks",
    "nine",
    "resplit",
    "shorter",
    "double",
    "lower",
    "forced",
    "replay",
    "matrix",
    "outer",
    "retained",
    "revisit",
    "outside",
    "check",
    "ledger",
    "witness",
    "execution",
    "windows",
    "primes",
    "stay",
    "eml",
    "fold",
    "square",
    "knots",
    "adaptive",
    "odd",
    "probes",
    "reliable",
    "search",
)


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    module = import_module(".twentyeight." + panel, package=__package__)
    return module.run(times, inputs)


def render(report):
    """Wrap long arrays of decimal masks without changing the array shape."""

    def wrap(match):
        margin = match.group(1)
        values = match.group(0).strip().split()
        return "\n".join(
            margin + " ".join(values[i : i + 16]) for i in range(0, len(values), 16)
        )

    return re.sub(r"(?m)^( +)\d+,?(?:\n\1\d+,?){20,}$", wrap, report_json(report))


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
