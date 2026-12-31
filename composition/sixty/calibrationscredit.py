"""Rollback by truthful two-level batches when the remaining depth permits."""

import argparse
import json
from pathlib import Path

from .calibrationsreserve import run

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(
        json.dumps(run(flexible=True), separators=(",", ":")) + "\n"
    )
