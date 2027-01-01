"""Compact deterministic JSON output for the LXIII studies."""

import argparse
import json
from pathlib import Path


def emit(run):
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    opt = p.parse_args()
    opt.out.write_text(
        json.dumps(run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
