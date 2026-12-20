"""Reproduce one Campaign XXII panel, keeping measurements separate."""

import argparse
import re
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign22"
PANELS = (
    "faces",
    "digits",
    "rdic",
    "union",
    "exchange",
    "paths",
    "transport",
    "lifts",
    "jets",
    "packing",
    "wires",
    "recovery",
    "fox",
    "clocks",
    "phase",
    "variations",
    "saturation",
    "all_masks",
    "representations",
    "pascal",
    "chiral",
    "comparisons",
    "intermediate",
    "boundary",
    "walsh",
    "rotations",
    "targets",
    "angles",
    "boxes",
    "compiler",
    "dispatch",
    "stock",
    "marks",
    "matrix",
    "automatic",
    "uncapped",
    "isomorphisms",
    "laderman",
    "nine",
    "deeper",
    "steering",
    "witness",
    "execution",
    "primes",
    "equal_work",
    "eml",
    "fold",
)


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    name = {
        "primes": "execution",
    }.get(panel, panel)
    module = import_module(".twentytwo." + name, package=__package__)
    return getattr(module, panel if panel != name else "run")(times, inputs)


def render(report):
    """Wrap long arrays of decimal masks without changing the array shape."""

    def wrap(match):
        margin = match.group(1)
        values = match.group(0).strip().split()
        return "\n".join(margin + " ".join(values[i : i + 16]) for i in range(0, len(values), 16))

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
