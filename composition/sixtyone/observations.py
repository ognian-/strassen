"""Common exact output writer for the LXI observations."""

import argparse
import json
from pathlib import Path


def emit(run):
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    path = p.parse_args().out
    path.write_text(json.dumps(run(), sort_keys=True, indent=1) + "\n")
