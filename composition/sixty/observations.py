"""Reproducible LX panels. All outputs have independent names and forecasts."""

import argparse
import json
from importlib import import_module
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    name = args.out.stem
    assert name.startswith("observations_")
    panel = import_module(f".{name}", package=__package__)
    args.out.write_text(
        json.dumps(panel.run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
