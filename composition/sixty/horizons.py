"""Reproduce the nine horizon investigations from the installed records."""

import argparse
import importlib
import json
from pathlib import Path


def run(panels):
    return {
        p: importlib.import_module(".horizons_" + p, __package__).run() for p in panels
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--parts",
        nargs="+",
        default=[
            "roster",
            "repair",
            "meta",
            "prime",
            "integral",
            "contact",
            "origin",
            "polygon",
        ],
    )
    args = parser.parse_args()
    args.out.write_text(
        json.dumps(
            run(args.parts), indent=2, sort_keys=True, default=lambda t: t.item()
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
