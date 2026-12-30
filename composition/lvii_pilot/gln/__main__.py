"""Reproduce the finite mathematics of the gln review without invoking a Lean project."""

import argparse
import json
from importlib import import_module
from pathlib import Path

BASE = Path(__file__).resolve().parents[3]
ARCHIVE = BASE / "artifacts" / "campaign57_pilot"
PANELS = (
    "monomials",
    "density",
    "place_fan",
    "stable",
    "modtwo",
    "polar_graph",
    "gluing",
    "segre",
    "polar",
    "unit_torus",
    "strong",
    "crystal",
    "slopes",
    "operators",
    "nested",
    "adaptive",
    "newton",
    "boundary",
    "one_variable",
    "probe_cycles",
    "probe_checks",
    "signed_plane",
    "positive_probes",
    "probe_space",
    "fano",
    "norms",
    "menus",
    "socle",
    "global_sample",
    "sumsets",
    "clock_ring",
    "siblings",
    "separation",
    "pencil",
    "positive",
    "affine",
    "conjugate",
    "alias",
    "gain",
    "k3lattice",
    "recognition",
    "k3graph",
    "kummer",
    "shift_grid",
    "odd_twists",
    "resolution",
    "acquisition",
    "real_traces",
    "arity",
    "marked_order",
    "quarters",
    "selectors",
    "clifford",
    "covariance",
    "zeta_bands",
    "cup",
    "translation",
    "reducibility",
    "levels",
    "whittaker",
    "lifting",
    "jets",
    "parity",
    "unramified",
    "arthur",
    "fibres",
    "similitudes",
    "conormal",
    "smoothing",
    "isolate",
    "descent",
    "network",
    "punctures",
    "legendre",
    "clock",
    "thin",
    "integral",
    "apartments",
    "turns",
    "masks",
    "thirty",
    "jumps",
    "angles",
    "square",
    "global_twists",
    "pascal",
    "triality",
    "twists",
    "calendars",
    "cycles",
    "sp4",
    "deck",
    "induction",
    "frobenius",
    "collision",
    "folded",
    "release",
    "chambers",
    "crossings",
    "flags",
    "excursion",
    "monodromy",
    "satake",
    "normalization",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panels", nargs="*")
    parser.add_argument("--out", type=Path, help="write to a fresh directory")
    parser.add_argument(
        "--poly-complex",
        type=Path,
        help="also verify the relevant poly_complex records",
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
        if args.out.resolve() == ARCHIVE.resolve():
            parser.error("choose a separate destination")
    for s in args.panels or PANELS:
        if s not in PANELS:
            parser.error(f"unknown panel {s}, choose from {PANELS}")
        module = import_module(f".{s}", package=__package__)
        r = module.run()
        if args.poly_complex and hasattr(module, "old_panel"):
            print(s, "poly_complex", module.old_panel(args.poly_complex))
        data = (
            json.dumps(r, sort_keys=True, allow_nan=False, indent=2) + "\n"
        ).encode()
        name = f"gln_{s}.json"
        if args.out:
            (args.out / name).write_bytes(data)
        elif (ARCHIVE / name).read_bytes() != data:
            raise SystemExit(f"verification failed for {s}")
        print(s, len(data), flush=True)


if __name__ == "__main__":
    main()
