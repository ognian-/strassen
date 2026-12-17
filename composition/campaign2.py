"""Reproduce the two independent lines of Gadget Composition II."""
import argparse
import json

from .census import census
from .controls import arithmetic
from .panels import deep, matched, matrix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="panel", required=True)
    panels = {"planes": matched, "matrix": matrix, "arithmetic": arithmetic, "census": census}
    for name in panels:
        commands.add_parser(name)
    commands.add_parser("deep").add_argument("--cache", help="verified offline JKU corpus")
    args = parser.parse_args()
    if args.panel == "deep":
        result = deep(args.cache)
    else:
        result = panels[args.panel]()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
