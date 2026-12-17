"""Reproduce the three independent panels of Gadget Composition IV."""
import argparse
from dataclasses import asdict, is_dataclass
import json

from .higher import exclusion, tables
from .shared_edits import panels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="panel", required=True)
    for name in ("marks", "shared"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--cache", help="verified Campaign I corpus")
    commands.add_parser("arithmetic")
    args = parser.parse_args()
    if args.panel == "arithmetic":
        result = dict(exclusion=exclusion(), sample=tables())
    elif args.panel == "shared":
        result = panels(args.cache)
    else:
        from .marks import comparisons
        result = comparisons(args.cache)
    print(json.dumps(result, indent=2, default=lambda x: asdict(x) if is_dataclass(x) else str(x)))


if __name__ == "__main__":
    main()
