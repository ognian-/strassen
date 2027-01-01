"""Reopen all possible shortest outer positions for a fixed twelve-walk chronology."""

import argparse
import json
from pathlib import Path

from .issued_bridges import run as roster


def run():
    path = Path("artifacts/campaign61/issued_twelve.json")
    return roster(json.loads(path.read_text())["prefix"][-1])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
