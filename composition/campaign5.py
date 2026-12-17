"""Campaign V experiments. All outputs go to stdout. No network or source writes."""

import argparse
import json
from pathlib import Path

from . import (
    cancellation,
    exchanges,
    execution,
    marked_frames,
    noncut,
    ownership,
    prime_search,
    residuals,
)
from .campaign4b import _encode


def run(panel, cache=None, evidence=None):
    if panel == "composition":
        return dict(
            frames=marked_frames.panel(),
            noncut=noncut.exclusion(),
            signs=noncut.sign_triangle(),
            histories=exchanges.panel(evidence),
        )
    if panel == "compiler":
        return cancellation.panel(cache)
    if panel == "primes":
        return dict(ownership=ownership.pilot(), polynomials=prime_search.panel())
    if panel == "execution":
        return dict(execution=execution.panel(), constraints=residuals.panel())
    if panel == "timing":
        return list(prime_search.benchmark())
    raise ValueError("unknown experiment")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "panel", choices=("composition", "compiler", "primes", "execution", "timing")
    )
    parser.add_argument("--cache", help="Campaign I cache of verified JKU hosts")
    parser.add_argument("--evidence", type=Path, help="read-only poly_complex evidence directory")
    args = parser.parse_args()
    print(json.dumps(run(args.panel, args.cache, args.evidence), default=_encode, indent=2))
