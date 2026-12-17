"""Reproduce the two lines of Gadget Composition III offline."""
import argparse
from dataclasses import asdict
import json
from random import Random

from .geometry import multiply
from .optimize import edits
from .panels import cut_rank
from .rectangular import SHAPES, census
from .search import Stats, complete, minimum_recipes


def matched_three():
    """Compare optional partial-plane extension with branching at slack three."""
    shape = (4,)*3
    target = multiply(2)
    rng = Random(3)
    cases = [target] + [target ^ (1 << i) for i in (0, 5, 10, 15)]
    cases.extend(rng.getrandbits(64) for _ in range(10))
    results = []
    for t in cases:
        if cut_rank(shape, t) != 4:
            raise ArithmeticError("wrong matched budget")
        row = dict(tensor=t)
        for key, slack in (("branch", 2), ("extend", 3)):
            stats = Stats()
            answer = complete(shape, t, 7, stats=stats, max_slack=slack)
            row[key] = dict(found=answer is not None, **asdict(stats))
        if row["branch"]["found"] != row["extend"]["found"]:
            raise ArithmeticError("different binary decisions")
        results.append(row)
    recipes = list(minimum_recipes(shape, target, 7))
    return dict(cases=results, matrix=len(recipes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="panel", required=True)
    commands.add_parser("three")
    rect = commands.add_parser("rectangular")
    rect.add_argument("--shape", choices=["".join(map(str, s)) for s in SHAPES])
    opt = commands.add_parser("optimize")
    opt.add_argument("--cache", help="verified JKU cache for the four classic schemes")
    args = parser.parse_args()
    if args.panel == "rectangular":
        result = census((tuple(map(int, args.shape)),) if args.shape else SHAPES)
    elif args.panel == "optimize":
        result = edits(args.cache)
    else:
        result = matched_three()
    print(json.dumps(result, indent=2, default=asdict))


if __name__ == "__main__":
    main()
