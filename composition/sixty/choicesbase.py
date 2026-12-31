"""Common deterministic JSON entry point for the LX choice experiments."""

import argparse
import json
from pathlib import Path


def emit(run):
    p = argparse.ArgumentParser(description=run.__doc__)
    p.add_argument("--out", required=True, type=Path)
    target = p.parse_args().out
    result = (
        json.dumps(run(), sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
    )
    target.write_text(result)
