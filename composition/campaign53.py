"""Reproduce one Campaign LIII panel, keeping measurements separate."""

import argparse
from graphlib import TopologicalSorter
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json
from .campaign28 import render

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign53"
PANELS = tuple(
    sorted(
        f.stem
        for f in Path(__file__).with_name("fiftythree").glob("*.py")
        if not f.stem.startswith("_") and f.stem != "common"
    )
)

# Earlier campaign archives remain read-only. These dependencies refer
# specifically to the LIII --inputs directory for a fresh run.
REQUIRES = {
    "chains": ("products",),
    "dates": ("batches", "permits"),
    "editsets": ("installs",),
    "focus": ("smooth", "lookahead"),
    "forests": ("focus", "radii", "smooth"),
    "foxfaces": ("fox",),
    "openings": ("compiler",),
    "ordercost": ("orders",),
    "permits": ("batches",),
    "queries": ("versions",),
    "seals": ("editsets",),
    "selector": ("receipts",),
    "simplicial": ("orders",),
    "slopes": ("foxfaces",),
    "smooth": ("lookahead",),
    "stackcurve": ("metasearch",),
    "templates": ("forests",),
    "walks": ("focus", "forests"),
}
ORDER = tuple(
    TopologicalSorter({k: REQUIRES.get(k, ()) for k in PANELS}).static_order()
)
if set(ORDER) != set(PANELS) or not REQUIRES.keys() <= set(PANELS):
    raise ValueError("A panel listed in the LIII dependency graph is missing")


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    module = import_module(".fiftythree." + panel, package=__package__)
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
