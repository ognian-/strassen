"""A single witness across shifted measurements and moving nodes."""

import argparse
import json
from pathlib import Path

from . import north_edit, north_gaps, north_long, north_rights, north_strip


def run():
    return {
        "one_day": north_rights.run(),
        "separation": north_gaps.run(),
        "strips": north_strip.run(),
        "long": north_long.run(),
        "digits": north_edit.run(),
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
