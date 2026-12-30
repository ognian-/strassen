"""Reproduce one Campaign LVII panel, keeping measurements separate."""

import argparse
import ast
from graphlib import TopologicalSorter
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .fiftysix._output import render, report_json

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign57"
# These families split the proofs for a single receipt across several modules.
HELPERS = frozenset(
    {
        "common",
        "choicesbase",
        "horizons_advice",
        "horizons_geometry",
        "horizons_levels",
        "horizons_purchases",
        "horizons_rank",
    }
)
PANELS = tuple(
    sorted(
        f.stem
        for f in Path(__file__).with_name("fiftyseven").glob("*.py")
        if not f.stem.startswith(("_", "observations_", "rightsets_"))
        and f.stem not in HELPERS
    )
)


# Earlier campaign archives remain read-only. These dependencies refer
# specifically to the LVII --inputs directory for a fresh run.
def prerequisites(name):
    """Read literal panel edges without importing numerical or native modules."""
    path = Path(__file__).with_name("fiftyseven") / f"{name}.py"
    source = path.read_text()
    if "REQUIRES" not in source:
        return ()
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(v, ast.Name) and v.id == "REQUIRES" for v in node.targets
        ):
            return tuple(ast.literal_eval(node.value))
    raise ValueError(f"{name} must declare prerequisites as a literal tuple")


REQUIRES = {name: deps for name in PANELS if (deps := prerequisites(name))}
ORDER = tuple(
    TopologicalSorter({k: REQUIRES.get(k, ()) for k in PANELS}).static_order()
)
if set(ORDER) != set(PANELS) or not REQUIRES.keys() <= set(PANELS):
    raise ValueError("A panel listed in the LVII dependency graph is missing")


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    module = import_module(".fiftyseven." + panel, package=__package__)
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
    if not __debug__:
        parser.error("checks require assertions")
    times = {}
    start = perf_counter()
    report = run(opt.panel, times, opt.inputs)
    times["total"] = perf_counter() - start
    print(render(report))
    if opt.seconds:
        opt.seconds.write_text(report_json(times) + "\n")


if __name__ == "__main__":
    main()
