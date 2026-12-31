"""Small reproducible Campaign LX panels."""

import argparse
import json
from pathlib import Path


def emit(run):
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    opt = p.parse_args()
    opt.out.write_text(json.dumps(run(), separators=(",", ":"), sort_keys=True) + "\n")
